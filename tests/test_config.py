from pathlib import Path

from ai_helpdesk.core.config import Settings, get_settings


def test_default_settings_are_local() -> None:
    settings = Settings(_env_file=None)

    assert settings.environment == "local"
    assert settings.ollama_base_url == "http://localhost:11434"
    assert settings.ollama_model == "gemma4:e4b"
    assert settings.chatwoot_base_url == "http://localhost:3080"
    assert settings.chatwoot_account_id is None
    assert settings.chatwoot_api_access_token is None


def test_get_settings_returns_cached_instance(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()

    try:
        first = get_settings()
        second = get_settings()

        assert first is second
    finally:
        get_settings.cache_clear()
