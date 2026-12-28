import os
from typing import Any
from langchain.chat_models import init_chat_model
from src.config import MODEL_CONFIGS, MAX_TOKENS

def get_model():
    """Build available chat models in priority order and chain them with fallbacks."""
    models = []
    for cfg in MODEL_CONFIGS:
        if key := os.getenv(cfg.env_var):
            kwargs: dict[str, Any] = {"base_url": cfg.base_url} if cfg.base_url else {}
            models.append(
                init_chat_model(
                    model=cfg.model,
                    model_provider=cfg.provider,
                    api_key=key,
                    max_tokens=MAX_TOKENS,
                    **kwargs
                )
            )
    if not models:
        raise RuntimeError("No API key found in .env")

    return (models[0].with_fallbacks(models[1:]) if len(models) > 1
            else models[0])
