# Control de la entrega

Completa esta tabla con evidencia real antes de enviar la tarea. Los enlaces previstos no demuestran por sí solos que un recurso ya exista o funcione.

| Requisito | Evidencia | Estado inicial |
| --- | --- | --- |
| Aplicación RAG | `app.py`, `rag/core.py`, `rag/models.py`, `data/` | Implementada y probada con modelos reales y consulta desde la interfaz |
| Repositorio público | https://github.com/Rodrig0496/tiendarag | Publicado; commit inicial `9445ca5` |
| Automatización | https://github.com/Rodrig0496/tiendarag/actions/runs/47528236930 | Jobs `test` y `docker` correctos; `HF_TOKEN` configurado; despliegue rechazado con HTTP 402 por requisito de PRO |
| Proveedor público | https://huggingface.co/spaces/Rodrig0496/tiendarag | Pendiente: elegir hosting compatible con la cuenta |
| Artículo individual | `docs/ARTICULO_DEVTO.md` | Redactado; publicación manual en Dev.to |
| URL del artículo | Añadir URL después de publicar | Pendiente |

## Validación local

Las pruebas con vectores controlados verifican la lógica del motor, no la calidad del modelo real. Consulta `VALIDACION.md` para los resultados observados en esta preparación.

## Antes de entregar

- Abrir el repositorio sin sesión iniciada.
- Guardar URL de un workflow con los tres jobs correctos.
- Probar al menos una consulta en el Space público después del despliegue.
- Añadir capturas reales al artículo.
- Publicar el artículo desde la cuenta personal de cada integrante.
- Entregar los tres enlaces: repositorio, aplicación y artículo.
