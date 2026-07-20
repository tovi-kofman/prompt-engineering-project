"""Gradio app: natural language instruction -> Windows CLI command.

Run with:
    uv run app.py
"""

import gradio as gr
from llm_client import generate_command, PROMPTS_DIR

PROMPT_VERSIONS = sorted(
    p.stem.replace("_system_prompt", "") for p in PROMPTS_DIR.glob("*_system_prompt.txt")
)


def run(instruction: str, prompt_version: str) -> str:
    if not instruction.strip():
        return ""
    try:
        return generate_command(instruction, prompt_version)
    except Exception as exc:  # surface API/config errors in the UI instead of crashing
        return f"ERROR: {exc}"


with gr.Blocks(title="NL → CLI Agent") as demo:
    gr.Markdown(
        "# Natural Language → CLI Command\n"
        "Describe what you want to do (Hebrew or English) and the agent will produce the "
        "matching Windows cmd.exe command using the selected prompt version."
    )
    with gr.Row():
        prompt_version_dd = gr.Dropdown(
            choices=PROMPT_VERSIONS,
            value=PROMPT_VERSIONS[-1] if PROMPT_VERSIONS else None,
            label="Prompt version",
        )
    instruction_box = gr.Textbox(
        label="Instruction",
        placeholder="לדוגמה: מה כתובת ה-IP של המחשב שלי",
        lines=2,
    )
    output_box = gr.Textbox(label="Generated output", lines=2)
    submit_btn = gr.Button("Generate", variant="primary")

    submit_btn.click(run, inputs=[instruction_box, prompt_version_dd], outputs=output_box)
    instruction_box.submit(run, inputs=[instruction_box, prompt_version_dd], outputs=output_box)

if __name__ == "__main__":
    demo.launch()
