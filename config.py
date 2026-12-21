"""Project settings in one place. Values come from .env, with safe defaults."""
import os

from dotenv import load_dotenv

load_dotenv()

# --- model settings ---
MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5")
MODEL_OPENROUTER = os.getenv("OPENROUTER_MODEL", "anthropic/claude-sonnet-5-5")  # stage 3 backup
MAX_TOKENS = int(os.getenv("MAX_TOKENS", "1024"))  # .env values are strings
TEMPERATURE = float(os.getenv("TEMPERATURE", "0.3"))
MAX_ROUNDS = int(os.getenv("MAX_ROUNDS", "8"))  # safety limit: max LLM calls per question

# --- API keys ---
# priority order: first = lecturer's key, then fallbacks
KEY_NAMES = ["ANTHROPIC_API_KEY", "ANTHROPIC_API_KEY_FALLBACK"]
