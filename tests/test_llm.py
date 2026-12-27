from langchain_anthropic import ChatAnthropic
from langchain_core.runnables.fallbacks import RunnableWithFallbacks
from langchain_openai import ChatOpenAI
import pytest

from src import config, llm


def _clear_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    for cfg in config.MODEL_CONFIGS:
        monkeypatch.delenv(cfg.env_var, raising=False)


def test_get_model_raises_without_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_keys(monkeypatch)
    with pytest.raises(RuntimeError, match="No API key"):
        llm.get_model()


def test_get_model_single_key_returns_plain_model(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_keys(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-anthropic-key")

    model = llm.get_model()
    assert isinstance(model, ChatAnthropic)
    assert not isinstance(model, RunnableWithFallbacks)


def test_get_model_multiple_keys_chains_fallbacks_in_order(monkeypatch: pytest.MonkeyPatch) -> None:
    _clear_keys(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "primary-key")
    monkeypatch.setenv("ANTHROPIC_API_KEY_FALLBACK", "fallback-key")
    monkeypatch.setenv("OPENROUTER_API_KEY", "openrouter-key")

    chain = llm.get_model()
    assert isinstance(chain, RunnableWithFallbacks)
    assert isinstance(chain.runnable, ChatAnthropic)
    assert len(chain.fallbacks) == 2
    assert isinstance(chain.fallbacks[0], ChatAnthropic)
    assert isinstance(chain.fallbacks[1], ChatOpenAI)
    assert chain.fallbacks[1].openai_api_base == "https://openrouter.ai/api/v1"
