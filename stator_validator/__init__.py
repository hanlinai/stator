"""Stator (SN11) validator."""
from .env import env

__version__ = "1.2.0"


def release_version() -> str:
    """The version this validator reports: the image's release (STATOR_VALIDATOR_VERSION) when an image sets it,
    else this package's. One number for operators, logs and the provider's validator roster."""
    return (env("VALIDATOR_VERSION") or "").strip() or __version__
