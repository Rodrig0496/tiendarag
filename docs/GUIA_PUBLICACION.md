# Publicación y evidencias

## Qué solicita el ingeniero

Cada integrante debe publicar un artículo sobre una aplicación RAG. La entrega debe permitir abrir un repositorio público, comprobar un despliegue automatizado y utilizar una aplicación alojada en un proveedor público. Hugging Face Spaces cumple el papel de proveedor SaaS de esta propuesta.

## GitHub

Destino previsto: `Rodrig0496/tiendarag`. Si el repositorio ya está publicado, basta con comprobar los archivos desde una ventana sin sesión iniciada. Si falta publicarlo:

1. Abre https://github.com/new.
2. Nombre: `tiendarag`. Visibilidad: **Public**. Si tienes estos archivos localmente, no agregues README ni licencia desde el formulario.
3. Desde esta carpeta ejecuta lo siguiente, omitiendo los pasos que ya hayas realizado:

```powershell
git init -b main
git add .
git commit -m "feat: aplicación RAG y despliegue automático en Spaces"
git remote add origin https://github.com/Rodrig0496/tiendarag.git
git push -u origin main
```

La carpeta `.venv`, las cachés y `.env` están excluidas por `.gitignore`. Revisa `git status` antes del commit. Los secretos se guardan en GitHub Actions, nunca en Git.

## Hugging Face y automatización

1. Abre https://huggingface.co/new-space.
2. Propietario: `Rodrig0496`; nombre: `tiendarag`; SDK: **Docker**; visibilidad: **Public**; hardware: CPU básico disponible para tu cuenta. Evita seleccionar hardware de pago si no lo necesitas.
3. Abre https://huggingface.co/settings/tokens. Crea personalmente un token granular que permita escribir el contenido del Space `Rodrig0496/tiendarag`. Si tu cuenta exige permisos adicionales para consultar su estado, permite también leer ese recurso. Copia el token sin compartirlo por chat.
4. Abre https://github.com/Rodrig0496/tiendarag/settings/secrets/actions. Crea un **New repository secret** llamado `HF_TOKEN` y pega el token como valor.
5. En https://github.com/Rodrig0496/tiendarag/actions selecciona **Pruebas y despliegue RAG** → **Run workflow**, rama `main`.
6. Espera los tres jobs en verde. Un código sincronizado todavía puede estar construyéndose: `deploy` comprueba la revisión en ejecución.
7. Abre https://huggingface.co/spaces/Rodrig0496/tiendarag y pregunta por devoluciones. La primera consulta descarga los modelos. Conserva una captura de la respuesta y de los fragmentos.

Si usas un token de escritura amplio, el script también puede crear el Space. El procedimiento anterior permite limitar el token a un Space creado por ti. El hardware, los tiempos y las cuotas se deben comprobar en la cuenta del proveedor.

## Capturas recomendadas

1. Repositorio con la etiqueta **Public**, el usuario y los archivos principales.
2. GitHub Actions con `test`, `docker` y `deploy` en verde, mostrando el commit.
3. Aplicación del Space con una respuesta y su tabla de evidencia.
4. Artículo publicado en Dev.to con título y URL.

No publiques capturas con tokens. Las capturas se toman de la ejecución real; no son imágenes ilustrativas ni resultados supuestos.

## Dev.to: usar el archivo Markdown

1. Abre `docs/ARTICULO_DEVTO.md`. Revisa el contenido y ajústalo a lo que hiciste y comprobaste personalmente.
2. Abre https://dev.to/new y usa el editor Markdown.
3. Copia el contenido completo. Si Dev.to ya agregó un bloque `---` de metadatos, reemplázalo por el del archivo para evitar duplicarlo.
4. Sube tus capturas con el botón de imágenes del editor e insértalas junto al paso correspondiente.
5. Deja `published: false` mientras revisas. Comprueba **Preview**, enlaces, código y capturas; después publica desde el editor.
6. Copia la URL pública a `docs/ENTREGA.md` y a la tarea del curso.

No basta con subir el `.md` al repositorio: el docente también pide el artículo publicado. Si todos comparten el mismo repositorio, cada integrante debe explicar su aporte, redactar su experiencia y publicar desde su propia cuenta.

## Demostración breve para sustentar

1. Presenta el problema: consultar políticas comerciales desde documentos.
2. Pregunta «¿Cuántos días tengo para devolver un producto?» y compara el plazo de 15 días con el fragmento recuperado.
3. Pregunta por el envío a Tacna y comprueba costo, plazo y condición de envío gratuito.
4. Prueba una pregunta sin respuesta en el corpus. Revisa si el modelo se abstiene; si inventa algo, explica la limitación y conserva la evidencia para mejorarlo.
5. Abre `rag/core.py`: fragmentación, embeddings, producto escalar y top-k.
6. Abre el workflow y una ejecución terminada para demostrar que el despliegue no fue una carga manual de archivos.
