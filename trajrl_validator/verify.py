"""Forwards to stator_validator.verify (see this package's __init__)."""
import sys

from stator_validator.verify import main  # noqa: F401

if __name__ == "__main__":
    sys.exit(main())
