"""The validator's former package name. It forwards to stator_validator, so that an entry point or a command made
before the rename (trajrl-validator, python -m trajrl_validator.verify) keeps working."""
from stator_validator import __version__, release_version  # noqa: F401
