"""The compose file passes a setting under its new name, taking the value from the former name when only
that is set, and keeps the state volume an existing deployment already has."""
import os
import pathlib
import re
import shutil
import subprocess

import pytest

F = pathlib.Path(__file__).parent.parent.joinpath("docker/docker-compose.validator.yml")
C = F.read_text()
D = pathlib.Path(__file__).parent.parent.joinpath("docker/Dockerfile.validator").read_text()


def test_compose_passes_old_names():
    for name in ["WALLET", "HOTKEY", "API", "MASTER_HOTKEY", "OWNER_HOTKEY", "NETUID", "NETWORK", "TEAM_KEYS"]:
        assert re.search(rf"STATOR_{name}: \$\{{STATOR_{name}:-\$\{{TRAJRL_{name}", C), name
    assert "${STATOR_API:-${TRAJRL_API:-https://provider.stator.io}}" in C


def test_compose_has_no_required_marker():
    # Compose evaluates a nested ${OLD:?…} even when the new name is set, so the file cannot require a value:
    # the validator itself stops with "missing required env STATOR_…".
    assert ":?" not in C


@pytest.mark.parametrize("prefix", ["TRAJRL_", "STATOR_"])
def test_compose_resolves_either_family(prefix):
    if shutil.which("docker") is None or subprocess.run(["docker", "compose", "version"], capture_output=True).returncode:
        pytest.skip("no docker compose here")
    e = {"PATH": os.environ["PATH"], "HOME": "/h",
         **{prefix + k: v for k, v in {"WALLET": "w", "HOTKEY": "k", "MASTER_HOTKEY": "m", "OWNER_HOTKEY": "o", "API": "https://x"}.items()}}
    r = subprocess.run(["docker", "compose", "-f", str(F), "config"], capture_output=True, text=True, env=e)
    assert r.returncode == 0, r.stderr
    for line in ["STATOR_WALLET: w", "STATOR_HOTKEY: k", "STATOR_MASTER_HOTKEY: m", "STATOR_OWNER_HOTKEY: o",
                 "STATOR_API: https://x", 'STATOR_NETUID: "11"']:
        assert line in r.stdout, line


def test_compose_keeps_state_volume():
    assert "trajrl-state:/var/lib/trajrl" in C


def test_image_runs_the_new_command_on_the_same_volume():
    assert 'CMD ["stator-validator"]' in D and "CMD stator-health" in D
    assert 'VOLUME ["/var/lib/trajrl"]' in D


def test_nothing_pins_the_state_files():
    # A STATOR_* value set by the image or the compose file would override an operator's TRAJRL_STATE_FILE.
    assert "STATE_FILE" not in C + D and "HEARTBEAT_FILE" not in C + D
