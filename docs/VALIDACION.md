# Validación observada el 5 de diciembre de 2026

## Pruebas del motor

`python -m unittest discover -s tests -v`: **9 pruebas correctas**.

Comprueban fragmentación y solapamiento, corpus vacío, filtros de formato, trazabilidad de fuentes, orden y umbral de recuperación, preguntas inválidas, abstención sin evidencia y respuesta vacía del generador.

## Dependencias e interfaz

Dependencias instaladas en un entorno virtual de Python 3.11.9. `pip check`: sin dependencias incompatibles. La importación de `app` construye correctamente los componentes Gradio. La compilación de `app.py`, `rag/` y `scripts/` termina correctamente.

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

El repositorio `Rodrig0496/tiendarag` fue creado como público mediante GitHub. El despliegue remoto necesita que el propietario configure `HF_TOKEN`. Las pruebas locales no sustituyen una ejecución satisfactoria del workflow ni una consulta al Space público.
