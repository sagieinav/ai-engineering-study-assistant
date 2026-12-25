"""Project settings in one place. Values come from .env, with safe defaults."""
import os
from dotenv import load_dotenv
from dataclasses import dataclass

load_dotenv()

# --- provider & model settings ---
@dataclass(frozen=True)
class ModelConfig:
    provider: str
    env_var: str # API key env var name in .env
    model: str
    base_url: str | None = None

MODELS = {
    "opus": os.getenv("OPUS_MODEL", "claude-opus-5-6"),
    "sonnet": os.getenv("SONNET_MODEL", "claude-sonnet-5-6"),
    "openrouter-opus": os.getenv("OPENROUTER_OPUS_MODEL", "anthropic/claude-opus-5-6"),
    "openrouter-sonnet": os.getenv("OPENROUTER_SONNET_MODEL", "anthropic/claude-sonnet-5-6")
}

MODEL_CONFIGS: list[ModelConfig] = [
    ModelConfig("anthropic", "ANTHROPIC_API_KEY", MODELS["sonnet"]),
    ModelConfig("anthropic", "ANTHROPIC_API_KEY_FALLBACK", MODELS["sonnet"]),
    ModelConfig("openai", "OPENROUTER_API_KEY", MODELS["openrouter-sonnet"], "https://openrouter.ai/api/v1"),
]

MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))  # .env values are strings
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))
MAX_ROUNDS = int(os.getenv("MAX_ROUNDS", "8"))  # safety limit: max LLM calls per question
