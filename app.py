"""Gradio web interface for the live demo.
    python app.py        (opens a local page, only on this computer)
Demo reports go to data/demo, so the experiment reports in outputs/ are never overwritten.
"""
import contextlib
import io

import gradio as gr

import baseline
from litagent import cache
from litagent.config import DATA_DIR
from main import run

DEMO_DIR = DATA_DIR / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)
STRATEGIES = ["reflection", "cot", "role", "basic", "baseline"]


def run_ui(topic: str, strategy: str, papers: float):
    log = io.StringIO()
    try:
        with contextlib.redirect_stdout(log):
            if strategy == "baseline":
                baseline.run(topic, int(papers), DEMO_DIR)
            else:
                run(topic, strategy, int(papers), DEMO_DIR)
        name = f"{cache.slug(topic)}__{strategy}"
        report = (DEMO_DIR / f"{name}.md").read_text(encoding="utf-8")
        return report, log.getvalue()
    except SystemExit as e:  # baseline: topic not run yet
        return f"**Error:** {e}", log.getvalue()
    except Exception as e:
        return f"**Error:** {type(e).__name__}: {e}", log.getvalue()


with gr.Blocks(title="Multimodal Literature Review Agent") as demo:
    gr.Markdown("# 📚 Multimodal Multi-Agent Literature Review\n"
                "Search Agent → Vision & Document Agent → Synthesizer ⇄ Critic")
    with gr.Row():
        topic = gr.Textbox(label="Research topic", value="retrieval augmented generation evaluation", scale=3)
        strategy = gr.Dropdown(STRATEGIES, value="reflection", label="Prompt strategy")
        papers = gr.Slider(3, 10, value=5, step=1, label="Number of papers")
    btn = gr.Button("Run", variant="primary")
    with gr.Tabs():
        with gr.Tab("Literature review"):
            report = gr.Markdown()
        with gr.Tab("Agent log"):
            log = gr.Textbox(lines=20, show_label=False)
    btn.click(run_ui, [topic, strategy, papers], [report, log])

if __name__ == "__main__":
    demo.launch()
