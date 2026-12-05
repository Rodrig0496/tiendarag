"""Pruebas deterministas de recuperación y abstención; sin descargar modelos."""

import tempfile
import unittest
from pathlib import Path

import numpy as np

from rag.core import Chunk, NO_EVIDENCE, VectorIndex, answer, load_documents, split_text


class FixedEncoder:
    def encode(self, sentences, **kwargs):
        vectors = {"devoluciones": [1., 0., 0.], "envíos": [0., 1., 0.],
                   "¿cómo devuelvo?": [0.8, 0.6, 0.], "astronomía": [0., 0., 1.]}
        return np.array([vectors[text] for text in sentences])


class RecordingGenerator:
    def __init__(self):
        self.calls = []

    def generate(self, question, hits):
        self.calls.append((question, hits))
        return "Respuesta basada en los documentos [F1]."


class RagTests(unittest.TestCase):
    def setUp(self):
        self.index = VectorIndex([
            Chunk("devoluciones.md", 1, "devoluciones"),
            Chunk("envios.md", 1, "envíos"),
        ], FixedEncoder())
        self.generator = RecordingGenerator()

    def test_chunk_overlap_and_last_character(self):
        text = "abcdefghijklmnopq"
        pieces = split_text(text, size=8, overlap=3)
        self.assertEqual(pieces, ["abcdefgh", "fghijklm", "klmnopq"])
        self.assertEqual(pieces[0] + "".join(p[3:] for p in pieces[1:]), text)

    def test_empty_text_and_invalid_windows(self):
        self.assertEqual(split_text("   \n"), [])
        for size, overlap in [(0, 0), (8, 8), (8, -1)]:
            with self.assertRaises(ValueError):
                split_text("abc", size, overlap)

    def test_ranking_threshold_and_source_traceability(self):
        hits = self.index.search("¿cómo devuelvo?", top_k=2, threshold=0.7)
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].chunk.source, "devoluciones.md")
        self.assertAlmostEqual(hits[0].score, 0.8)

    def test_no_evidence_never_calls_generator(self):
        response, hits = answer("astronomía", self.index, self.generator)
        self.assertEqual(response, NO_EVIDENCE)
        self.assertEqual(hits, [])
        self.assertEqual(self.generator.calls, [])

    def test_generator_receives_ranked_evidence(self):
        response, hits = answer("  ¿cómo devuelvo?  ", self.index, self.generator)
        self.assertIn("[F1]", response)
        self.assertEqual(self.generator.calls[0], ("¿cómo devuelvo?", hits))
        self.assertEqual(hits[0].chunk.source, "devoluciones.md")

    def test_invalid_questions_do_not_call_generator(self):
        for question in ["  ", "x" * 501]:
            with self.assertRaises(ValueError):
                answer(question, self.index, self.generator)
        self.assertEqual(self.generator.calls, [])

    def test_empty_model_response_abstains(self):
        class EmptyGenerator:
            def generate(self, question, hits):
                return " "
        response, hits = answer("¿cómo devuelvo?", self.index, EmptyGenerator())
        self.assertEqual(response, NO_EVIDENCE)
        self.assertTrue(hits)

    def test_loads_only_supported_files_and_preserves_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "politica.md").write_text("Política de devoluciones", encoding="utf-8")
            (folder / "secreto.env").write_text("no indexar", encoding="utf-8")
            (folder / "vacio.txt").write_text("", encoding="utf-8")
            chunks = load_documents(folder)
            self.assertEqual(len(chunks), 1)
            self.assertEqual(chunks[0].source, "politica.md")
            self.assertEqual(chunks[0].number, 1)

    def test_empty_corpus_fails_explicitly(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                load_documents(Path(tmp))


if __name__ == "__main__":
    unittest.main()
