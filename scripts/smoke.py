"""Prueba de integración REAL (descarga modelos; no forma parte del CI ligero)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag.core import answer
from rag.models import get_generator, get_index


def main():
    question = "¿Cuántos días tengo para devolver un producto?"
    index = get_index()
    hits = index.search(question)
    if not hits or hits[0].chunk.source != "devoluciones.md":
        raise SystemExit("La recuperación no identificó la política de devoluciones.")
    response, hits = answer(question, index, get_generator())
    print(json.dumps({"question": question, "answer": response, "sources": [
        {"document": hit.chunk.source, "chunk": hit.chunk.number, "score": hit.score}
        for hit in hits
    ]}, ensure_ascii=False, indent=2))
    if "15" not in response:
        raise SystemExit("El modelo no respondió el plazo esperado. Revisa el prompt y las fuentes.")
    print("Integración real correcta: recuperación y generación del plazo de 15 días.")


if __name__ == "__main__":
    main()
