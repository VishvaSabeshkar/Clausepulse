import base64
import secrets

import pytest

from api.settings import get_settings


@pytest.fixture
def valid_env(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    env = {
        "JWT_SIGNING_KEY": secrets.token_urlsafe(48),
        "PASSWORD_PEPPER": secrets.token_urlsafe(48),
        "REFRESH_TOKEN_KEY": secrets.token_urlsafe(48),
        "EMAIL_INDEX_KEY": secrets.token_urlsafe(48),
        "DATA_ENC_KEY": base64.b64encode(secrets.token_bytes(32)).decode(),
    }
    for name, value in env.items():
        monkeypatch.setenv(name, value)
    get_settings.cache_clear()
    return env
