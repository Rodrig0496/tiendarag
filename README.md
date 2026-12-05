---
title: TiendaRAG
emoji: 📚
colorFrom: indigo
colorTo: green
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# TiendaRAG: asistente documental en español

Aplicación de Retrieval-Augmented Generation (RAG) con Python, Gradio, Sentence Transformers y Qwen. Responde preguntas sobre documentos de una tienda ficticia y permite revisar los fragmentos recuperados. No necesita una API de generación de pago: ambos modelos se ejecutan en CPU.

**Repositorio público:** https://github.com/Rodrig0496/tiendarag

**Space previsto:** https://huggingface.co/spaces/Rodrig0496/tiendarag

El despliegue del Space requiere configurar `HF_TOKEN` en GitHub Actions y una cuenta habilitada para crear Spaces Docker. La API confirmó el 5 de diciembre de 2026 que Docker/Gradio en CPU requiere PRO; el intento de esta cuenta fue rechazado con HTTP 402. Consulta `docs/ENTREGA.md` para las evidencias reales.

## Arquitectura

```text
data/*.md y *.txt → fragmentos → embeddings normalizados → índice NumPy
                                                             ↑
pregunta → embedding → similitud coseno → top 3 fragmentos ────┘
                                           ↓
                          contexto + pregunta → Qwen → respuesta
                                           └────────→ tabla de fuentes

push a main → pruebas → Docker + HTTP /config → sincronización a Spaces
                                               → build y estado RUNNING
```

El índice se construye una vez por proceso y reside en memoria. No se entrena el LLM. Cada consulta es independiente. Si ningún fragmento supera el umbral de similitud, el motor se abstiene sin llamar al generador. Un fragmento relevante puede no contener la respuesta: el prompt también pide abstenerse, pero un modelo pequeño todavía puede inventar información.

## Ejecutar localmente

Requisito: Python 3.11 y acceso a Internet para instalar dependencias y descargar los modelos en la primera consulta. Reserva varios GB de disco para el entorno y los modelos; la latencia depende de tu CPU y de la red.

Windows PowerShell:

```powershell
git clone https://github.com/Rodrig0496/tiendarag.git
cd tiendarag
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Linux/macOS:

```bash
git clone https://github.com/Rodrig0496/tiendarag.git
cd tiendarag
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Abre http://localhost:7860. La interfaz se inicia sin descargar los modelos; la primera consulta los carga. Los documentos incluidos son públicos y ficticios. Para usar otros documentos, reemplaza `data/*.md` o `data/*.txt` y reinicia la aplicación. No añadas datos privados a un repositorio público.

## Verificación

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/smoke.py
```

El primer comando comprueba recuperación, orden, umbral, trazabilidad, fragmentación y abstención con vectores controlados. El segundo descarga los modelos reales y comprueba que la política de devoluciones sea recuperada y que la respuesta incluya el plazo de 15 días. No equivale a una evaluación exhaustiva del modelo.

Docker:

```bash
docker build -t tiendarag .
docker run --rm -p 7860:7860 tiendarag
```

## Despliegue automático en Hugging Face Spaces

1. Crea un repositorio **público**, dedicado a esta aplicación, llamado `tiendarag` en GitHub. Sube este proyecto a la rama `main`.
2. En https://huggingface.co/settings/tokens crea un token con permisos de escritura para tu Space. Para este proyecto no hacen falta permisos de facturación. Si usas un token granular, crea antes un Space **público**, SDK **Docker**, llamado `tiendarag` y limita el acceso a ese recurso.
3. En GitHub → repositorio → Settings → Secrets and variables → Actions, crea el secreto **HF_TOKEN** con ese valor. Nunca lo pegues en el código ni en el artículo.
4. Opcionalmente, crea la variable **HF_SPACE_ID** con `Rodrig0496/tiendarag`. Ese es también el valor predeterminado del workflow.
5. Ejecuta Actions → **Pruebas y despliegue RAG** → Run workflow, o realiza un push a `main`.
6. Comprueba que los jobs `test`, `docker` y `deploy` estén en verde. Abre el Space y realiza una consulta para comprobar también la descarga e inferencia de los modelos.

El job `deploy` crea el Space público si no existe, copia solamente los archivos necesarios y espera hasta 20 minutos a que **la revisión subida** llegue a `RUNNING`. Sin `HF_TOKEN`, falla con un mensaje que indica cómo configurarlo. Las pull requests ejecutan pruebas y Docker, sin usar el secreto ni publicar. `scripts/deploy.py` sincroniza y elimina las versiones previas de los archivos de aplicación: utiliza un Space dedicado a este proyecto.

El CI comprueba que la interfaz arranque; no descarga los pesos ni mide la calidad de las respuestas. La prueba real se ejecuta con `scripts/smoke.py` y la consulta pública. El hardware y su disponibilidad dependen de Hugging Face; selecciona CPU y revisa las condiciones de tu cuenta antes de contratar recursos. Un Space inactivo puede dormir y necesitar tiempo para reiniciar.

## Modelos y decisiones

| Componente | Elección | Motivo |
| --- | --- | --- |
| Interfaz | Gradio | Formulario y evidencia en una misma página |
| Embeddings | paraphrase-multilingual-MiniLM-L12-v2 | Búsqueda semántica multilingüe |
| Recuperación | NumPy, coseno, top 3 | Suficiente para un corpus pequeño; sin base externa |
| Generación | Qwen2.5-0.5B-Instruct | Modelo instructivo pequeño, ejecutable en CPU |
| Empaquetado | Docker, Python 3.11 | Entorno replicable |
| Automatización | GitHub Actions → Spaces | Pruebas antes de publicar |

Los fragmentos tienen 300 caracteres y 60 de solapamiento. Son pequeños para limitar el contexto y reducir el truncamiento del encoder, cuyo límite depende de su tokenizer. El umbral `0.32` es una configuración inicial de demostración y debe calibrarse con preguntas del dominio. La similitud no es una medida de confianza factual. Las dependencias directas están fijadas; los pesos se descargan por su identificador sin fijar revisión, por lo que su reproducibilidad no es absoluta.

## Límites

Modelo pequeño con posibles errores en español, respuestas incorrectas o citas mal atribuidas. Mostrar fuentes permite comprobar la respuesta, pero no la valida automáticamente. El prompt no elimina ataques de inyección. Esta demo no ofrece autenticación, límites por usuario, ingesta de PDF, OCR ni memoria de conversación. La cola limita las consultas simultáneas; no sustituye medidas de control de abuso para producción. Para un corpus grande conviene una base vectorial y una evaluación de recuperación y fidelidad.

## Entrega académica

- `docs/ARTICULO_DEVTO.md`: artículo en español para Dev.to.
- `docs/GUIA_PUBLICACION.md`: pasos para publicar y obtener evidencias.
- `docs/ENTREGA.md`: comprobación de los requisitos del ingeniero.

El artículo se publica desde tu cuenta de Dev.to. Si el trabajo es grupal, cada integrante debe publicar su propia explicación y citar el repositorio compartido según la indicación del docente.

## Referencias

- [Docker Spaces](https://huggingface.co/docs/hub/spaces-sdks-docker)
- [Carga de archivos con huggingface_hub](https://huggingface.co/docs/huggingface_hub/guides/upload)
- [Modelo de embeddings](https://huggingface.co/sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2)
- [Modelo Qwen](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)
- [Gradio](https://www.gradio.app/docs)

Licencia MIT para el código del proyecto. Los modelos conservan sus propias licencias y condiciones.
