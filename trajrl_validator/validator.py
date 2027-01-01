"""Forwards to stator_validator.validator (see this package's __init__)."""
from stator_validator.validator import healthcheck, main  # noqa: F401

if __name__ == "__main__":
    main()
