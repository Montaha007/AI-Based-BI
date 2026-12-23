"""Model factory. Every agent gets its model here, so swapping models is one line in settings.yaml."""
from __future__ import annotations

from langchain_ollama import ChatOllama

from .config import env, settings


def unload(role: str) -> None:
    """Frees the memory of a model. With 8 GB of RAM two models do not fit at the same time."""
    from ollama import Client

    try:
        Client(host=env("OLLAMA_BASE_URL", "http://localhost:11434")).generate(model=settings()["models"][role], keep_alive=0)
    except Exception as e:
        print(f"Could not unload the {role} model: {e}")


def get_llm(role: str = "reasoner"):
    """role: 'coder', 'reasoner' or 'judge' (see config/settings.yaml)."""
    cfg = settings()["models"]
    return ChatOllama(
        model=cfg[role],
        temperature=cfg.get("temperature", 0),
        # Ollama silently cuts prompts longer than its context window: always set it.
        num_ctx=cfg.get(f"num_ctx_{role}", cfg.get("num_ctx", 8192)),
        num_predict=cfg.get("num_predict", 1500),   # stops a small model that repeats itself forever
        keep_alive=cfg.get("keep_alive", "10m"),
        num_gpu=cfg.get("num_gpu"),                 # 0 = processor only, empty = let Ollama decide
        base_url=env("OLLAMA_BASE_URL", "http://localhost:11434"),
    )
