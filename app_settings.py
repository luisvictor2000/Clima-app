"""Persistência local: chave da API, unidades e última cidade."""

import json
import os
from pathlib import Path

_CONFIG_NAME = "clima_app_settings.json"


def config_file() -> Path:
    return Path(__file__).resolve().parent / _CONFIG_NAME


def load_settings() -> dict:
    path = config_file()
    if not path.is_file():
        return {"api_key": "", "last_city": "", "units": "metric"}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {"api_key": "", "last_city": "", "units": "metric"}
    return {
        "api_key": str(data.get("api_key", "")).strip(),
        "last_city": str(data.get("last_city", "")).strip(),
        "units": data.get("units", "metric") if data.get("units") in (
            "metric", "imperial") else "metric",
    }


def save_settings(api_key: str, last_city: str, units: str) -> None:
    if units not in ("metric", "imperial"):
        units = "metric"
    payload = {
        "api_key": api_key.strip(),
        "last_city": last_city.strip(),
        "units": units,
    }
    path = config_file()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def effective_api_key(settings: dict) -> str:
    return (
        settings.get("api_key", "").strip()
        or os.environ.get("OPENWEATHER_API_KEY", "").strip()
    )
