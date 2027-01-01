"""The compose file passes a setting under its new name, taking the value from the former name when only
that is set, and keeps the state volume an existing deployment already has."""
import json
import os
import pathlib
import re
import shutil
import subprocess

import pytest

F = pathlib.Path(__file__).parent.parent.joinpath("docker/docker-compose.validator.yml")
C = F.read_text()
D = pathlib.Path(__file__).parent.parent.joinpath("docker/Dockerfile.validator").read_text()


NAMES = ["WALLET", "HOTKEY", "API", "MASTER_HOTKEY", "OWNER_HOTKEY", "NETUID", "NETWORK", "TEAM_KEYS", "PINNED_RAILS",
         "POLL_S", "RESUBMIT_BLOCKS", "DRY_RUN"]


def test_compose_passes_both_families_through():
    # A name with no value passes the operator's own setting into the container, where the validator decides
    # (STATOR_* first). The file gives no values of its own: one would hide the other family's.
    for name in NAMES:
        for family in ("STATOR_", "TRAJRL_"):
            assert re.search(rf"^      - {family}{name}$", C, re.M), family + name
    assert "${" not in C.replace("${HOME}", "")


def passed(config_json):
    # In compose's resolved configuration a name the operator did not set is null: it is not passed at all.
    e = json.loads(config_json)["services"]["validator"].get("environment", {})
    return {k: v for k, v in e.items() if v is not None}


def config(env):
    if shutil.which("docker") is None or subprocess.run(["docker", "compose", "version"], capture_output=True).returncode:
        pytest.skip("no docker compose here")
    r = subprocess.run(["docker", "compose", "-f", str(F), "config", "--format", "json"], capture_output=True, text=True,
                       env={"PATH": os.environ["PATH"], "HOME": "/h", **env})
    assert r.returncode == 0, r.stderr
    return passed(r.stdout)


@pytest.mark.parametrize("prefix", ["TRAJRL_", "STATOR_"])
def test_compose_resolves_either_family(prefix):
    given = {prefix + k: v for k, v in {"WALLET": "w", "HOTKEY": "k", "MASTER_HOTKEY": "m", "OWNER_HOTKEY": "o", "API": "https://x"}.items()}
    assert config(given) == given  # exactly what the operator set, under the names they used


def test_compose_keeps_an_empty_value_and_both_names():
    got = config({"STATOR_TEAM_KEYS": "", "TRAJRL_TEAM_KEYS": "k", "STATOR_API": "https://new", "TRAJRL_API": "https://old"})
    assert got == {"STATOR_TEAM_KEYS": "", "TRAJRL_TEAM_KEYS": "k", "STATOR_API": "https://new", "TRAJRL_API": "https://old"}


def test_compose_reads_an_env_file(tmp_path):
    (tmp_path / "e").write_text("TRAJRL_WALLET=w\nTRAJRL_API=https://x\n")
    if shutil.which("docker") is None:
        pytest.skip("no docker here")
    r = subprocess.run(["docker", "compose", "--env-file", str(tmp_path / "e"), "-f", str(F), "config", "--format", "json"],
                       capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": "/h"})
    assert r.returncode == 0, r.stderr
    assert passed(r.stdout) == {"TRAJRL_WALLET": "w", "TRAJRL_API": "https://x"}


def test_compose_keeps_state_volume():
    assert "trajrl-state:/var/lib/trajrl" in C


def test_image_runs_the_new_command_on_the_same_volume():
    assert 'CMD ["stator-validator"]' in D and "CMD stator-health" in D
    assert 'VOLUME ["/var/lib/trajrl"]' in D


def test_nothing_pins_the_state_files():
    # A STATOR_* value set by the image or the compose file would override an operator's TRAJRL_STATE_FILE.
    assert "STATE_FILE" not in C + D and "HEARTBEAT_FILE" not in C + D
