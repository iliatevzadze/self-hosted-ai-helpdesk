from ai_helpdesk.core.config import Settings, get_settings


def test_default_settings_are_local() -> None:
    settings = Settings()

    assert settings.environment == "local"
    assert settings.ollama_base_url == "http://localhost:11434"
    assert settings.ollama_model == "gemma4:e4b"
    assert settings.chatwoot_base_url == "http://localhost:3080"
    assert settings.chatwoot_account_id is None
    assert settings.chatwoot_api_access_token is None


def test_get_settings_returns_cached_instance() -> None:
    first = get_settings()
    second = get_settings()

    assert first is second
