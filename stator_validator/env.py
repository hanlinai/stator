"""The one place environment variables are read. A setting NAME is STATOR_NAME; TRAJRL_NAME, its former name,
is still read when STATOR_NAME is not set. Set means present, even if empty."""
from __future__ import annotations

import os
from collections.abc import Mapping

NEW, OLD = "STATOR_", "TRAJRL_"


def env(name: str, default: str | None = None, environ: Mapping[str, str] | None = None) -> str | None:
    e = os.environ if environ is None else environ
    if NEW + name in e:
        return e[NEW + name]
    if OLD + name in e:
        return e[OLD + name]
    return default


def shadowed(environ: Mapping[str, str] | None = None) -> list[str]:
    """The TRAJRL_* variables that are ignored because a STATOR_* variable of another value is set."""
    e = os.environ if environ is None else environ
    return sorted(k for k in e if k.startswith(OLD) and NEW + k[len(OLD):] in e and e[NEW + k[len(OLD):]] != e[k])
