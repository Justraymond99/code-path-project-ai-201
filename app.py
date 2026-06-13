"""Gradio web UI for The Unofficial Guide."""
import gradio as gr

from query import ask


def handle_query(question: str):
    if not question.strip():
        return "Enter a question.", ""
    try:
        result = ask(question.strip())
        sources = "\n".join(f"• {s}" for s in result["sources"])
        return result["answer"], sources
    except Exception as e:
        return f"Error: {e}", ""


with gr.Blocks(title="The Unofficial Guide") as demo:
    gr.Markdown(
        "# The Unofficial Guide\n"
        "Ask questions about Riverside State CS professors, exams, and student advice. "
        "Answers are grounded in collected student documents with source citations."
    )
    inp = gr.Textbox(
        label="Your question",
        placeholder="e.g. Which professor gives the most useful coding feedback?",
        lines=2,
    )
    btn = gr.Button("Ask", variant="primary")
    answer = gr.Textbox(label="Answer", lines=8)
    sources = gr.Textbox(label="Retrieved from", lines=4)

    btn.click(handle_query, inputs=inp, outputs=[answer, sources])
    inp.submit(handle_query, inputs=inp, outputs=[answer, sources])

if __name__ == "__main__":
    demo.launch()
