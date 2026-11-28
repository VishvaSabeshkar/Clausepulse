import base64

import pytest

from api.settings import SettingsError, load_settings


def test_valid_secrets_load(valid_env: dict[str, str]) -> None:
    assert len(load_settings().data_enc_key) == 32


def test_missing_secret_is_rejected(valid_env, monkeypatch) -> None:
    monkeypatch.delenv("PASSWORD_PEPPER")
    with pytest.raises(SettingsError, match="PASSWORD_PEPPER"):
        load_settings()


def test_short_secret_is_rejected_without_leaking_it(valid_env, monkeypatch) -> None:
    monkeypatch.setenv("JWT_SIGNING_KEY", "too-short")
    with pytest.raises(SettingsError, match="JWT_SIGNING_KEY") as error:
        load_settings()
    assert "too-short" not in str(error.value)


def test_reused_secret_is_rejected(valid_env, monkeypatch) -> None:
    monkeypatch.setenv("PASSWORD_PEPPER", valid_env["JWT_SIGNING_KEY"])
    with pytest.raises(SettingsError, match="unique"):
        load_settings()


def test_wrong_size_aes_key_is_rejected(valid_env, monkeypatch) -> None:
    monkeypatch.setenv("DATA_ENC_KEY", base64.b64encode(b"x" * 16).decode())
    with pytest.raises(SettingsError, match="DATA_ENC_KEY"):
        load_settings()
