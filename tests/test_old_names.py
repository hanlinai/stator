"""The former names of the package still work: an entry point made before the rename, and python -m."""
import importlib
import subprocess
import sys


def test_old_entry_points_resolve():
    old = importlib.import_module("trajrl_validator.validator")
    new = importlib.import_module("stator_validator.validator")
    assert old.main is new.main and old.healthcheck is new.healthcheck


def test_old_module_runs_as_main():
    r = subprocess.run([sys.executable, "-m", "trajrl_validator.verify", "--help"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_versions_match():
    import stator_validator
    import trajrl_validator

    assert trajrl_validator.__version__ == stator_validator.__version__ == "1.2.0"
