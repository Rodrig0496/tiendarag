# Validación observada el 5 de diciembre de 2026

## Pruebas del motor

`python -m unittest discover -s tests -v`: **9 pruebas correctas**.

Comprueban fragmentación y solapamiento, corpus vacío, filtros de formato, trazabilidad de fuentes, orden y umbral de recuperación, preguntas inválidas, abstención sin evidencia y respuesta vacía del generador.

## Dependencias e interfaz

Dependencias instaladas en un entorno virtual de Python 3.11.9. `pip check`: sin dependencias incompatibles. La importación de `app` construye correctamente los componentes Gradio. La compilación de `app.py`, `rag/` y `scripts/` termina correctamente.

El servidor local respondió correctamente a HTTP `/config`. Una consulta desde el navegador completó la recuperación y generación, presentó la respuesta de 15 días y mostró las tres filas de evidencia. La primera consulta de esa instancia, incluida la carga de los modelos desde la caché, informó 47.7 segundos. Es una medición puntual de esta máquina; no representa la latencia del Space ni una media de rendimiento.

## CI público

En [la ejecución inicial de GitHub Actions](https://github.com/Rodrig0496/tiendarag/actions/runs/47528236930), el job `test` pasó y el job `docker` construyó la imagen Linux, inició el contenedor y comprobó HTTP `/config` correctamente. La validación no incluyó inferencia remota con los modelos.

## Integración con los modelos reales

Se ejecutó `scripts/smoke.py` con los pesos descargados de MiniLM multilingüe y Qwen2.5-0.5B-Instruct, en CPU. Corpus: **4 documentos, 11 fragmentos**.

Pregunta:

> ¿Cuántos días tengo para devolver un producto?

Respuesta observada:

> El cliente tiene 15 días calendario desde la recepción para solicitar una devolución. El producto debe estar sin uso, con su empaque y comprobante de compra. Para iniciar el trámite, debe escribir a devoluciones@tiendarag.example indicando el número de pedido.

Fuentes recuperadas:

| Documento | Fragmento | Similitud aproximada |
| --- | --- | --- |
| devoluciones.md | 2 | 0.6621 |
| devoluciones.md | 1 | 0.6558 |
| devoluciones.md | 3 | 0.6557 |

La prueba terminó correctamente. El modelo no añadió referencias `[F1]` en esta respuesta, pese a la instrucción; la interfaz presenta la evidencia recuperada por separado. No se debe describir esta comprobación como garantía de citas correctas ni como evaluación general de exactitud.

## Despliegue público

El repositorio `Rodrig0496/tiendarag` fue publicado como público mediante GitHub (commit inicial `9445ca5`). El propietario configuró `HF_TOKEN` y se reejecutó el job `deploy` (intento 2). Hugging Face rechazó la creación del Space Docker con HTTP **402 Payment Required** e indicó que alojar Docker/Gradio sobre CPU requiere una suscripción PRO. El despliegue público todavía no está completado; el secreto sí está configurado.

La [documentación vigente de Spaces](https://huggingface.co/docs/hub/spaces-overview) confirma que los Static Spaces siguen siendo gratuitos, mientras que crear Spaces Gradio/Docker sobre cómputo requiere un plan de pago. La alternativa estática supone ejecutar los modelos en el navegador y cambiar la implementación y el artículo; no equivale a desplegar este servidor Python tal cual.
