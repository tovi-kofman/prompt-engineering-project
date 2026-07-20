"""Thin wrapper around the Anthropic API used by both the Gradio app and the eval harness."""

import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
import anthropic

load_dotenv()

PROMPTS_DIR = Path(__file__).parent / "prompts"
MODEL = "claude-sonnet-4-6"


@lru_cache(maxsize=None)
def load_prompt(version: str) -> str:
    """version like 'v1', 'v2', 'v3' -> contents of prompts/v{n}_system_prompt.txt"""
    path = PROMPTS_DIR / f"{version}_system_prompt.txt"
    if not path.exists():
        raise FileNotFoundError(f"No prompt file for version '{version}' at {path}")
    return path.read_text(encoding="utf-8").strip()


@lru_cache(maxsize=None)
def _client() -> anthropic.Anthropic:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return anthropic.Anthropic(api_key=api_key)


def generate_command(instruction: str, prompt_version: str = "v3") -> str:
    """Send a natural-language instruction to the model using the given prompt version
    and return its raw text response (a single line per the prompt's output contract)."""
    system_prompt = load_prompt(prompt_version)

    response = _client().messages.create(
        model=MODEL,
        max_tokens=300,
        system=system_prompt,
        messages=[{"role": "user", "content": instruction}],
    )

    text_blocks = [b.text for b in response.content if b.type == "text"]
    return "\n".join(text_blocks).strip()
