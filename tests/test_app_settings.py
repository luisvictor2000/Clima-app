from pathlib import Path

import pytest

import app_settings


@pytest.fixture
def config_isolado(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redireciona o ficheiro de configuração para uma pasta temporária."""
    caminho = tmp_path / "clima_app_settings.json"
    monkeypatch.setattr(app_settings, "config_file", lambda: caminho)
    monkeypatch.delenv("OPENWEATHER_API_KEY", raising=False)
    return caminho


def test_load_sem_ficheiro_devolve_defaults(config_isolado: Path):
    assert app_settings.load_settings() == {"api_key": "", "last_city": "", "units": "metric"}


def test_save_e_load_roundtrip(config_isolado: Path):
    app_settings.save_settings("  abc123 ", " Lisboa ", "imperial")

    assert config_isolado.is_file()
    assert app_settings.load_settings() == {
        "api_key": "abc123",
        "last_city": "Lisboa",
        "units": "imperial",
    }


def test_units_invalidas_caem_para_metric(config_isolado: Path):
    app_settings.save_settings("k", "Porto", "kelvin")
    assert app_settings.load_settings()["units"] == "metric"


def test_ficheiro_corrompido_devolve_defaults(config_isolado: Path):
    config_isolado.write_text("{isto não é json", encoding="utf-8")
    assert app_settings.load_settings()["api_key"] == ""


def test_effective_api_key_usa_env_como_fallback(config_isolado: Path, monkeypatch):
    monkeypatch.setenv("OPENWEATHER_API_KEY", "da-env")
    assert app_settings.effective_api_key({"api_key": ""}) == "da-env"
    assert app_settings.effective_api_key({"api_key": "do-json"}) == "do-json"
