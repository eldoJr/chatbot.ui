"""User-configurable chatbot behaviour, persisted in SQLite."""
from __future__ import annotations

from dataclasses import asdict, dataclass

from . import config, db


@dataclass
class Settings:
    model: str = config.NVIDIA_MODEL
    temperature: float = config.DEFAULT_TEMPERATURE
    max_tokens: int = config.DEFAULT_MAX_TOKENS
    system_prompt: str = config.SYSTEM_PROMPT


def load() -> Settings:
    stored = db.get_settings()
    defaults = Settings()
    model = stored.get("model", defaults.model)
    if model not in config.MODELS:  # saved model was retired or removed
        model = defaults.model
    try:
        return Settings(
            model=model,
            temperature=float(stored.get("temperature", defaults.temperature)),
            max_tokens=int(stored.get("max_tokens", defaults.max_tokens)),
            system_prompt=stored.get("system_prompt", defaults.system_prompt),
        )
    except ValueError:  # corrupt stored value: fall back to defaults
        return defaults


def save(settings: Settings) -> None:
    db.save_settings(asdict(settings))


def load_theme() -> str:
    value = db.get_settings().get("theme", "dark")
    return value if value in ("dark", "light") else "dark"


def save_theme(mode: str) -> None:
    db.save_settings({"theme": mode})
