"""Project settings in one place. Values come from .env, with safe defaults."""
import os
import sys
from dotenv import load_dotenv
from dataclasses import dataclass

from src.constants import SERVER_SCRIPT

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

MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))
MAX_ROUNDS = int(os.getenv("MAX_ROUNDS", "8"))


# --- MCP settings ---
MCP_HOST = os.getenv("MCP_HOST", "localhost")
MCP_PORT = int(os.getenv("MCP_PORT", "8001"))
MCP_URL = os.getenv("MCP_URL", f"http://{MCP_HOST}:{MCP_PORT}/mcp")
MCP_STDIO_CONFIG = {
    "mcpServers": {
        "courses": {
            "command": sys.executable,
            "args": [str(SERVER_SCRIPT), "stdio"],
        }
    }
}
