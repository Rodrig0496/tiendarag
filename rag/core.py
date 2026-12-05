"""Núcleo RAG independiente de la interfaz y de los proveedores de modelos."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np


@dataclass(frozen=True)
class Chunk:
    source: str
    number: int
    text: str


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float


class Encoder(Protocol):
    def encode(self, sentences: list[str], **kwargs) -> np.ndarray: ...


class Generator(Protocol):
    def generate(self, question: str, hits: list[Hit]) -> str: ...


def split_text(text: str, size: int = 300, overlap: int = 60) -> list[str]:
    """Ventanas de caracteres con solapamiento; conserva todo el texto normalizado."""
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Se requiere size > overlap >= 0.")
    text = " ".join(text.split())
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        chunks.append(text[start:end])
        if end == len(text):
            break
        start = end - overlap
    return chunks


def load_documents(folder: Path) -> list[Chunk]:
    chunks = []
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
            for number, text in enumerate(split_text(path.read_text(encoding="utf-8")), 1):
                chunks.append(Chunk(path.name, number, text))
    if not chunks:
        raise ValueError("No hay documentos .md o .txt con contenido en data/.")
    return chunks


class VectorIndex:
    """Índice exacto en memoria: producto escalar de vectores normalizados."""

    def __init__(self, chunks: list[Chunk], encoder: Encoder):
        if not chunks:
            raise ValueError("El índice necesita al menos un fragmento.")
        self.chunks = chunks
        self.encoder = encoder
        self.vectors = np.asarray(encoder.encode(
            [chunk.text for chunk in chunks], normalize_embeddings=True,
            convert_to_numpy=True,
        ), dtype=np.float32)

    def search(self, question: str, top_k: int = 3, threshold: float = 0.32) -> list[Hit]:
        if top_k < 1:
            raise ValueError("top_k debe ser positivo.")
        query = np.asarray(self.encoder.encode(
            [question], normalize_embeddings=True, convert_to_numpy=True,
        ), dtype=np.float32)[0]
        scores = self.vectors @ query
        positions = np.argsort(-scores, kind="stable")[:top_k]
        return [Hit(self.chunks[int(i)], float(scores[i]))
                for i in positions if scores[i] >= threshold]


NO_EVIDENCE = "No encontré información suficiente en los documentos para responder."


def answer(question: str, index: VectorIndex, generator: Generator) -> tuple[str, list[Hit]]:
    question = question.strip()
    if not question:
        raise ValueError("Escribe una pregunta.")
    if len(question) > 500:
        raise ValueError("La pregunta debe tener como máximo 500 caracteres.")
    hits = index.search(question)
    if not hits:
        return NO_EVIDENCE, []
    response = generator.generate(question, hits).strip()
    if not response:
        return NO_EVIDENCE, hits
    return response, hits
