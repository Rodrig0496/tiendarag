"""Publicación ejecutada por GitHub Actions con el secreto HF_TOKEN."""

import os
import re
import time
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]
FILES = ["README.md", "Dockerfile", "requirements.txt", ".dockerignore",
         "app.py", "rag/*", "data/*"]


def main():
    token = os.environ.get("HF_TOKEN")
    repo_id = os.environ.get("HF_SPACE_ID", "Rodrig0496/tiendarag")
    if not token:
        raise SystemExit("Configura HF_TOKEN en los secretos de GitHub Actions.")
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo_id):
        raise SystemExit("HF_SPACE_ID debe tener el formato usuario/nombre.")
    api = HfApi(token=token)
    # Este nombre debe dedicarse a esta aplicación: la sincronización elimina
    # versiones remotas previas de los archivos de aplicación incluidos en FILES.
    api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="docker",
                    private=False, exist_ok=True)
    info = api.repo_info(repo_id=repo_id, repo_type="space")
    if info.private:
        raise SystemExit("El Space existente es privado; configúralo como público.")
    commit = api.upload_folder(
        repo_id=repo_id, repo_type="space", folder_path=str(ROOT),
        allow_patterns=FILES, delete_patterns=FILES,
        commit_message=f"Deploy GitHub {os.environ.get('GITHUB_SHA', 'local')}",
    )
    revision = commit.oid
    print(f"Código sincronizado: https://huggingface.co/spaces/{repo_id}/commit/{revision}")
    print("Esperando la construcción y el arranque de esta revisión...")
    # No confundir el RUNNING de la revisión anterior con un nuevo despliegue.
    for _ in range(80):
        runtime = api.get_space_runtime(repo_id)
        stage = getattr(runtime.stage, "value", runtime.stage)
        runtime_sha = (runtime.raw or {}).get("sha")
        print(f"Estado: {stage}; revisión: {runtime_sha}", flush=True)
        if runtime_sha == revision:
            if stage == "RUNNING":
                print(f"Demo desplegada: https://huggingface.co/spaces/{repo_id}")
                return
            if stage in {"BUILD_ERROR", "RUNTIME_ERROR", "CONFIG_ERROR"}:
                raise SystemExit("Falló el Space. Consulta los logs en Hugging Face.")
        time.sleep(15)
    raise SystemExit("No se confirmó RUNNING para esta revisión en 20 minutos. Revisa el Space.")


if __name__ == "__main__":
    main()
