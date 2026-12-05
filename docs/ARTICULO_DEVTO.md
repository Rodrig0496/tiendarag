---
title: "Construye una aplicación RAG en Python y automatiza su despliegue en Hugging Face"
published: false
description: "Un asistente en español que consulta documentos, genera respuestas con Qwen y muestra sus fuentes, con CI/CD mediante GitHub Actions."
tags: python, ai, rag, devops
---

Una tienda puede tener sus políticas de envíos, devoluciones y garantías perfectamente documentadas y, aun así, recibir las mismas preguntas todos los días. Buscar cada respuesta a mano consume tiempo. Pedírsela a un modelo de lenguaje sin darle los documentos puede producir una respuesta convincente con un plazo o un precio equivocado.

En este tutorial construiremos **TiendaRAG**, un asistente que busca fragmentos de documentos comerciales, los entrega a un modelo generativo y muestra la evidencia utilizada. El proyecto está pensado para una demostración académica de Inteligencia de Negocios: la empresa y sus políticas son ficticias.

El código prepara también un despliegue automático: un cambio en `main` ejecuta pruebas, construye el contenedor y publica la aplicación en Hugging Face Spaces.

**Requisito de alojamiento:** la versión Docker de este tutorial necesita una cuenta habilitada para crear Spaces con cómputo. La documentación vigente de Hugging Face indica que Docker y Gradio en CPU requieren PRO. En la preparación del proyecto, el despliegue fue rechazado con HTTP 402 por esta condición; todavía no hay una demo pública verificada. Los Static Spaces gratuitos requieren una implementación diferente, con inferencia en el navegador.

## Recursos del proyecto

- Repositorio: [Rodrig0496/tiendarag](https://github.com/Rodrig0496/tiendarag).
- Aplicación, una vez desplegada: [TiendaRAG en Hugging Face Spaces](https://huggingface.co/spaces/Rodrig0496/tiendarag).
- Automatización: [GitHub Actions](https://github.com/Rodrig0496/tiendarag/actions).

## ¿Qué es RAG?

**Retrieval-Augmented Generation**, o generación aumentada por recuperación, combina dos operaciones: encontrar información relevante y generar una respuesta utilizando esa información como contexto.

En nuestro caso, el recorrido es el siguiente:

```text
Documentos → fragmentos → embeddings → índice en memoria
                                          ↑
Pregunta → embedding → búsqueda por similitud
                              ↓
                 fragmentos más relevantes
                              ↓
                  contexto + pregunta → LLM
                              ↓
                   respuesta y fuentes visibles
```

Los embeddings representan textos como vectores numéricos. Al comparar el vector de la pregunta con los vectores de los documentos, podemos encontrar fragmentos relacionados aunque las palabras no coincidan exactamente.

El modelo generativo no aprende las políticas mediante entrenamiento. Las recibe durante cada consulta. Si cambiamos los documentos, reconstruimos el índice al reiniciar la aplicación.

RAG puede reducir respuestas sin fundamento, pero no garantiza exactitud: una búsqueda puede recuperar un fragmento incorrecto y el generador puede interpretar mal un fragmento correcto. Por eso mostraremos las fuentes.

## Tecnologías elegidas

| Componente | Herramienta |
| --- | --- |
| Lenguaje | Python 3.11 |
| Interfaz web | Gradio |
| Embeddings | Sentence Transformers, modelo multilingüe MiniLM |
| Índice vectorial | NumPy, en memoria |
| Modelo generativo | Qwen2.5-0.5B-Instruct |
| Contenedor | Docker |
| CI/CD | GitHub Actions |
| Alojamiento | Hugging Face Spaces |

Usamos un índice pequeño de búsqueda exacta para que el proceso resulte fácil de inspeccionar. Una base vectorial externa sería una opción para un corpus mayor. Los modelos se ejecutan en CPU dentro de la aplicación; no llamamos a una API comercial de generación por cada pregunta.

## 1. Preparar el proyecto

La estructura principal es:

```text
tiendarag/
├── app.py
├── rag/
│   ├── core.py
│   └── models.py
├── data/
│   ├── devoluciones.md
│   ├── envios.md
│   ├── garantia.md
│   └── pagos.md
├── tests/test_rag.py
├── scripts/
│   ├── deploy.py
│   └── smoke.py
├── Dockerfile
├── requirements.txt
└── .github/workflows/ci-cd.yml
```

Para ejecutarlo en Windows:

```powershell
git clone https://github.com/Rodrig0496/tiendarag.git
cd tiendarag
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Después abrimos `http://localhost:7860`. En Linux podemos utilizar `.venv/bin/python` en lugar de `.\.venv\Scripts\python.exe`.

La primera consulta necesita Internet para descargar los modelos y puede tardar varios minutos. Las consultas posteriores reutilizan el índice y los modelos mientras el proceso permanezca activo.

## 2. Crear una base documental

Los archivos de `data/` contienen información de demostración. Por ejemplo, la política de devoluciones indica:

```text
El cliente tiene 15 días calendario desde la recepción para solicitar
una devolución. El producto debe estar sin uso, con su empaque
y comprobante de compra.
```

La aplicación carga archivos `.md` y `.txt` en UTF-8. No permite subir archivos desde la interfaz: la base documental forma parte del repositorio y se actualiza con un nuevo despliegue.

## 3. Dividir los documentos

El motor normaliza los espacios y crea ventanas de **300 caracteres**, con **60 caracteres de solapamiento**. El solapamiento conserva parte del contexto entre fragmentos vecinos.

El tamaño se expresa en caracteres, no en tokens del modelo. Es una aproximación sencilla para estos documentos breves; en una aplicación con documentos heterogéneos convendría fragmentar por párrafos y controlar los tokens con el tokenizer.

Cada fragmento conserva el nombre del documento y su número. Esta información permite mostrar la procedencia después de recuperar el texto.

```python
@dataclass(frozen=True)
class Chunk:
    source: str
    number: int
    text: str
```

## 4. Generar embeddings y recuperar evidencia

Usamos [`paraphrase-multilingual-MiniLM-L12-v2`](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), un modelo de Sentence Transformers que permite trabajar con textos en varios idiomas.

El índice codifica los fragmentos y normaliza sus vectores:

```python
self.vectors = np.asarray(encoder.encode(
    [chunk.text for chunk in chunks],
    normalize_embeddings=True,
    convert_to_numpy=True,
), dtype=np.float32)
```

La pregunta se codifica con el mismo encoder. Como ambos conjuntos de vectores están normalizados, su producto escalar corresponde a la similitud coseno:

```python
scores = self.vectors @ query
positions = np.argsort(-scores, kind="stable")[:top_k]
```

Seleccionamos hasta tres fragmentos con una similitud mínima de `0.32`. Este valor es una configuración inicial para la demo; debe calibrarse con preguntas y documentos representativos. Una similitud de `0.8` no significa que una respuesta tenga un 80 % de probabilidad de ser correcta.

Si ningún fragmento supera el umbral, el motor devuelve:

```text
No encontré información suficiente en los documentos para responder.
```

En ese caso no ejecuta el generador. Sin embargo, que un fragmento supere el umbral tampoco asegura que contenga la respuesta exacta.

## 5. Generar una respuesta con Qwen

El segundo modelo es [`Qwen/Qwen2.5-0.5B-Instruct`](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct). Lo elegimos por su tamaño, que permite probar la generación en CPU, aceptando las limitaciones de un modelo pequeño.

El prompt incluye instrucciones para responder en español, utilizar solamente el contexto, citar referencias como `[F1]` y reconocer cuando falta información. Los fragmentos se identifican antes de enviarlos al modelo:

```python
context = "\n\n".join(
    f"[F{i}] {hit.chunk.source}, fragmento {hit.chunk.number}\n{hit.chunk.text}"
    for i, hit in enumerate(hits, 1)
)
```

La plantilla de conversación se construye con `apply_chat_template`. Después generamos hasta 180 tokens nuevos con `do_sample=False`. Finalmente decodificamos solo los tokens nuevos para que la interfaz no repita todo el prompt.

El código utiliza `torch.inference_mode()` y mantiene el modelo cargado mediante caché. Las consultas comparten una cola con una ejecución simultánea para limitar el consumo de memoria y CPU.

Pedir citas en el prompt no las valida automáticamente. La tabla de evidencia muestra los fragmentos realmente recuperados para que el lector pueda compararlos con la respuesta.

## 6. Construir la interfaz

Gradio muestra un campo de pregunta, ejemplos, una respuesta y una tabla con:

- Identificador de fuente, como `F1`.
- Nombre del documento y número de fragmento.
- Similitud semántica.
- Texto recuperado.

Podemos preguntar «¿Cuántos días tengo para devolver un producto?». La información esperada en los documentos es **15 días calendario desde la recepción**, junto con las condiciones de devolución. También podemos consultar envíos a Tacna, garantías y medios de pago.

Para evaluar el comportamiento fuera del corpus, podemos preguntar por descuentos de cumpleaños. Los documentos no describen esa política: debemos comprobar si el asistente reconoce la ausencia de información y registrar cualquier respuesta inventada.

## 7. Probar recuperación y generación

Las pruebas unitarias usan vectores controlados para comprobar la lógica sin depender de descargas ni de resultados variables del LLM:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Estas pruebas verifican orden de recuperación, umbral, procedencia, solapamiento y que no se invoque al generador cuando no existe evidencia recuperada.

Para probar los modelos reales ejecutamos:

```powershell
.\.venv\Scripts\python.exe scripts/smoke.py
```

Esta prueba exige que se recupere `devoluciones.md` y que la respuesta incluya el plazo de 15 días. Es una comprobación de integración puntual; no demuestra por sí sola la calidad general del asistente.

Una evaluación más completa incluiría un conjunto de preguntas con respuestas y documentos esperados, medición de recuperación, revisión de fidelidad y tiempos medidos en el hardware del despliegue.

En la validación local de esta versión, las nueve pruebas del motor pasaron. La integración con los modelos reales recuperó tres fragmentos de `devoluciones.md` y produjo el plazo correcto de 15 días. El generador no añadió las marcas `[F1]` solicitadas en esa respuesta: la tabla de evidencia sigue permitiendo revisar los fragmentos, pero este resultado muestra por qué no debemos asumir que el modelo siempre cumple el formato de citas. El registro está en `docs/VALIDACION.md` del repositorio.

## 8. Empaquetar con Docker

El contenedor parte de Python 3.11, instala las dependencias e inicia Gradio en `0.0.0.0:7860`. El proceso se ejecuta con un usuario sin privilegios de administrador.

```bash
docker build -t tiendarag .
docker run --rm -p 7860:7860 tiendarag
```

Para [Docker Spaces](https://huggingface.co/docs/hub/spaces-sdks-docker), el README comienza con metadatos que identifican el SDK y el puerto:

```yaml
---
title: TiendaRAG
sdk: docker
app_port: 7860
---
```

Los pesos se descargan durante la primera consulta y se guardan en la caché del contenedor. Si el entorno se reconstruye o pierde esa caché, debe descargarlos otra vez.

## 9. Automatizar el despliegue

El workflow de `.github/workflows/ci-cd.yml` contiene tres jobs:

| Job | Responsabilidad |
| --- | --- |
| `test` | Ejecutar pruebas y comprobar la compilación del código Python |
| `docker` | Construir la imagen e iniciar la interfaz; verificar HTTP `/config` |
| `deploy` | Sincronizar el código con Spaces y esperar la revisión en `RUNNING` |

Las pull requests ejecutan pruebas y Docker. El despliegue solo ocurre desde `main`, después de que los jobs anteriores terminen correctamente. También se puede iniciar manualmente con **Run workflow**.

Para configurarlo:

1. Publicamos el repositorio en GitHub.
2. Creamos un Space público `Rodrig0496/tiendarag`, con SDK Docker y hardware CPU disponible en nuestra cuenta.
3. Creamos personalmente un token de Hugging Face con escritura sobre ese Space.
4. Lo guardamos en GitHub → Settings → Secrets and variables → Actions como `HF_TOKEN`.
5. Ejecutamos el workflow y revisamos sus tres jobs.

El identificador del Space puede configurarse mediante la variable `HF_SPACE_ID`. El valor predeterminado del proyecto es `Rodrig0496/tiendarag`.

El script utiliza la [API de carga de Hugging Face](https://huggingface.co/docs/huggingface_hub/guides/upload) y sube únicamente archivos de la aplicación, dependencias y documentos de ejemplo. El artículo, los tests y los secretos no forman parte de esa sincronización.

No basta con confirmar la carga del código: el contenedor remoto todavía puede fallar al construirse o arrancar. Por eso el script espera que **el commit que acaba de subir** alcance el estado `RUNNING`, evitando confundirlo con una revisión anterior que siga ejecutándose.

La comprobación HTTP del CI valida el arranque de la interfaz. Después del despliegue también debemos realizar una consulta en el Space para verificar la descarga de modelos y la inferencia completa.

## 10. Relación con Inteligencia de Negocios

Este asistente permite consultar conocimiento no estructurado: políticas y procedimientos que no suelen estar disponibles como filas de una tabla. Puede complementar los tableros de una empresa ayudando a localizar información operativa y documentando la procedencia de una respuesta.

No reemplaza un almacén de datos ni ofrece automáticamente consultas SQL, indicadores financieros o análisis de ventas. Su alcance es la búsqueda y síntesis de documentos.

## Limitaciones y mejoras

TiendaRAG es una base de aprendizaje. El modelo puede equivocarse, la fragmentación puede cortar una oración y el índice reside en memoria. El prompt no elimina la inyección de instrucciones desde documentos. Tampoco incluimos autenticación, carga de PDF, OCR ni memoria de conversación.

Para ampliar el proyecto incorporaría una evaluación con preguntas del negocio, fragmentación por estructura, un modelo más capaz y una base vectorial si crece el corpus. Antes de usarlo con información interna harían falta controles de acceso y una revisión de la política de datos.

Hugging Face determina la disponibilidad y condiciones del hardware. Un Space puede dormir tras un periodo de inactividad, y la CPU limita la velocidad. Conviene medir estos aspectos en la demo real antes de prometer tiempos de respuesta.

El ejercicio muestra cómo conectar documentos, recuperación semántica, generación y automatización en una aplicación inspeccionable. La evidencia documental y la verificación del despliegue son partes tan necesarias como la respuesta que aparece en pantalla.

## Referencias

- [Sentence Transformers: modelo multilingüe MiniLM](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2).
- [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
- [Documentación de Gradio](https://www.gradio.app/docs).
- [Docker Spaces](https://huggingface.co/docs/hub/spaces-sdks-docker).
- [Carga de archivos con huggingface_hub](https://huggingface.co/docs/huggingface_hub/guides/upload).
- [GitHub Actions](https://docs.github.com/en/actions).
