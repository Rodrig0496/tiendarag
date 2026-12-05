"""Interfaz pública: python app.py."""

import logging
import time

import gradio as gr

from rag.core import answer
from rag.models import get_generator, get_index

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LazyGenerator:
    def generate(self, question, hits):
        return get_generator().generate(question, hits)


def respond(question):
    # Validar antes de descargar modelos o reservar recursos.
    question = question.strip()
    if not question or len(question) > 500:
        raise gr.Error("Escribe una pregunta de entre 1 y 500 caracteres.")
    started = time.perf_counter()
    try:
        response, hits = answer(question, get_index(), LazyGenerator())
    except Exception:
        logger.exception("Error al responder")
        raise gr.Error(
            "No se pudo completar la consulta. Si es el primer inicio, "
            "espera a que se descarguen los modelos y vuelve a intentarlo."
        ) from None
    rows = [[f"F{i}", hit.chunk.source, hit.chunk.number,
             round(hit.score, 3), hit.chunk.text]
            for i, hit in enumerate(hits, 1)]
    status = f"{len(hits)} fragmentos recuperados · {time.perf_counter() - started:.1f} s"
    return response, rows, status


with gr.Blocks(title="TiendaRAG | Asistente documental") as demo:
    gr.Markdown("""
# TiendaRAG
### Pregunta. Recupera evidencia. Comprueba la respuesta.
Asistente RAG en español sobre las políticas de una **tienda ficticia**.
Consulta envíos, devoluciones, garantías y pagos. Las fuentes aparecen debajo.
""")
    question = gr.Textbox(label="Tu pregunta", placeholder="¿Cuántos días tengo para devolver un producto?", max_lines=3)
    ask = gr.Button("Consultar documentos", variant="primary")
    gr.Examples(examples=[
        "¿Cuántos días tengo para devolver un producto?",
        "¿Cuánto cuesta el envío a Tacna?",
        "¿Cuánto dura la garantía?",
        "¿Qué medios de pago aceptan?",
        "¿Qué descuentos ofrecen por cumpleaños?",
    ], inputs=question)
    response = gr.Markdown(label="Respuesta")
    sources = gr.Dataframe(
        headers=["Fuente", "Documento", "Fragmento", "Similitud", "Texto recuperado"],
        datatype=["str", "str", "number", "number", "str"],
        interactive=False, label="Evidencia recuperada",
    )
    status = gr.Markdown()
    gr.Markdown("""
**Demostración académica.** Los datos comerciales son ficticios.
El modelo puede equivocarse: verifica los fragmentos originales.
La primera consulta descarga los modelos y puede tardar varios minutos.
La similitud indica cercanía semántica; no es una probabilidad de exactitud.
Cada consulta es independiente. No ingreses información personal.
""")
    ask.click(respond, inputs=question, outputs=[response, sources, status], concurrency_limit=1,
              concurrency_id="rag")
    question.submit(respond, inputs=question, outputs=[response, sources, status], concurrency_limit=1,
                    concurrency_id="rag")


if __name__ == "__main__":
    demo.queue(default_concurrency_limit=1, max_size=10).launch(
        server_name="0.0.0.0", server_port=7860, show_error=False,
    )
