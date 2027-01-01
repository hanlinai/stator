"""Configuration from environment. The master hotkey, owner hotkey and the
constitution (rails) are pinned here — never taken from the statement."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path

from .env import env as _env

RAILS_V2 = {"version": 2, "bonus_enabled": False, "bonus_budget_ppm": 100000,
            "bonus_cap_ppm": 200000}
# Rails v3: the miners' pool is 10% of the emission; the rest is recycled to the owner hotkey.
RAILS_V3 = {**RAILS_V2, "version": 3, "miner_pool_ppm": 100000}
# Both are accepted, so a validator can update before the tempo at which the provider site switches.
DEFAULT_RAILS = [RAILS_V2, RAILS_V3]


def default_state_dir(root: Path = Path("/var/lib")) -> Path:
    """Where the state and heartbeat files are kept: the former directory where there is one (a host that
    already ran the validator, and the image, whose volume is mounted there: an empty new directory would
    forget the last weights it landed), else the new one."""
    old = root / "trajrl"
    return old if old.is_dir() else root / "stator"


@dataclass
class Config:
    wallet: str
    hotkey: str
    api: str = "https://provider.stator.io"
    master_hotkey: str = ""
    owner_hotkey: str = ""
    netuid: int = 11
    network: str = "finney"
    poll_s: int = 60
    resubmit_blocks: int = 150
    state_file: str = field(default_factory=lambda: str(default_state_dir() / "validator-state.json"))
    heartbeat_file: str = field(default_factory=lambda: str(default_state_dir() / "heartbeat"))
    team_keys: set[str] = field(default_factory=set)
    pinned_rails: dict | list[dict] | None = field(default_factory=lambda: [dict(r) for r in DEFAULT_RAILS])
    dry_run: bool = False


def from_env(env: dict[str, str] | None = None) -> Config:
    """Each setting NAME is read from STATOR_NAME, else from TRAJRL_NAME, its former name."""
    e = os.environ if env is None else env

    def get(k: str, default: str = "") -> str:
        return _env(k, default, e)

    def need(k: str) -> str:
        v = get(k).strip()
        if not v:
            raise SystemExit(f"missing required env STATOR_{k}")
        return v

    rails_env = get("PINNED_RAILS").strip()
    if rails_env.lower() == "off":
        rails = None
    elif rails_env:
        rails = json.loads(rails_env)
    else:
        rails = [dict(r) for r in DEFAULT_RAILS]
    state = default_state_dir()
    return Config(
        wallet=need("WALLET"),
        hotkey=need("HOTKEY"),
        api=get("API", "https://provider.stator.io"),
        master_hotkey=need("MASTER_HOTKEY"),
        owner_hotkey=need("OWNER_HOTKEY"),
        netuid=int(get("NETUID", "11")),
        network=get("NETWORK", "finney"),
        poll_s=int(get("POLL_S", "60")),
        resubmit_blocks=int(get("RESUBMIT_BLOCKS", "150")),
        state_file=get("STATE_FILE", str(state / "validator-state.json")),
        heartbeat_file=get("HEARTBEAT_FILE", str(state / "heartbeat")),
        team_keys={k.strip() for k in get("TEAM_KEYS").split(",") if k.strip()},
        pinned_rails=rails,
        dry_run=get("DRY_RUN") in ("1", "true", "yes"),
    )
