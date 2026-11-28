import base64
import binascii
import os
from dataclasses import dataclass
from functools import lru_cache

MIN_SECRET_BYTES = 32
AES_KEY_BYTES = 32
_SECRET_NAMES = (
    "JWT_SIGNING_KEY",
    "PASSWORD_PEPPER",
    "REFRESH_TOKEN_KEY",
    "EMAIL_INDEX_KEY",
    "DATA_ENC_KEY",
)


class SettingsError(RuntimeError):
    """Startup config problem. Messages name secrets, never their values."""


# repr=False so a stray print/log of settings can't leak the keys
@dataclass(frozen=True, repr=False)
class Settings:
    jwt_signing_key: str
    password_pepper: str
    refresh_token_key: str
    email_index_key: str
    data_enc_key: bytes


def _read_secrets() -> dict[str, str]:
    missing = [name for name in _SECRET_NAMES if not os.environ.get(name)]
    if missing:
        raise SettingsError(f"Missing secrets: {', '.join(missing)}")
    return {name: os.environ[name] for name in _SECRET_NAMES}


def _check_strength(values: dict[str, str]) -> None:
    weak = [
        name
        for name, value in values.items()
        if name != "DATA_ENC_KEY" and len(value.encode()) < MIN_SECRET_BYTES
    ]
    if weak:
        raise SettingsError(
            f"Secrets under {MIN_SECRET_BYTES} bytes: {', '.join(weak)}"
        )
    # One key, one job: a reused key would let one leak break two protections
    if len(set(values.values())) != len(values):
        raise SettingsError("Each secret must be unique")


def _decode_aes_key(value: str) -> bytes:
    try:
        key = base64.b64decode(value, validate=True)
    except binascii.Error:
        raise SettingsError("DATA_ENC_KEY must be base64") from None
    if len(key) != AES_KEY_BYTES:
        raise SettingsError(f"DATA_ENC_KEY must decode to {AES_KEY_BYTES} bytes")
    return key


def load_settings() -> Settings:
    values = _read_secrets()
    _check_strength(values)
    return Settings(
        jwt_signing_key=values["JWT_SIGNING_KEY"],
        password_pepper=values["PASSWORD_PEPPER"],
        refresh_token_key=values["REFRESH_TOKEN_KEY"],
        email_index_key=values["EMAIL_INDEX_KEY"],
        data_enc_key=_decode_aes_key(values["DATA_ENC_KEY"]),
    )


@lru_cache
def get_settings() -> Settings:
    return load_settings()
