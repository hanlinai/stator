"""Settings under their new names (STATOR_*) and their former ones (TRAJRL_*) give the same configuration."""
from stator_validator import release_version
from stator_validator.config import default_state_dir, from_env

REQ = {"WALLET": "w", "HOTKEY": "h", "MASTER_HOTKEY": "m", "OWNER_HOTKEY": "o"}


def cfg(prefix, extra=None):
    return from_env({prefix + k: v for k, v in {**REQ, **(extra or {})}.items()})


def test_old_and_new_names_give_same_config():
    extra = {"API": "https://x", "NETUID": "12", "NETWORK": "test", "POLL_S": "5", "RESUBMIT_BLOCKS": "7",
             "STATE_FILE": "/s", "HEARTBEAT_FILE": "/h", "TEAM_KEYS": "a,b", "DRY_RUN": "1", "PINNED_RAILS": "off"}
    assert cfg("TRAJRL_", extra) == cfg("STATOR_", extra)
    assert cfg("STATOR_", extra).netuid == 12 and cfg("STATOR_", extra).pinned_rails is None


def test_default_api():
    assert cfg("STATOR_").api == "https://provider.stator.io"


def test_old_api_url_accepted():
    assert cfg("TRAJRL_", {"API": "https://provider.trajrl.com"}).api == "https://provider.trajrl.com"


def test_new_name_wins():
    e = {**{"STATOR_" + k: v for k, v in REQ.items()}, "STATOR_API": "https://new", "TRAJRL_API": "https://old"}
    assert from_env(e).api == "https://new"


def test_missing_required_names_the_new_variable():
    try:
        from_env({})
    except SystemExit as x:
        assert "STATOR_WALLET" in str(x)
    else:
        raise AssertionError("no error")


def test_state_dir_prefers_existing_old(tmp_path):
    assert default_state_dir(tmp_path) == tmp_path / "stator"
    (tmp_path / "trajrl").mkdir()  # as in the image, whose volume is mounted here, and on a host that used it
    assert default_state_dir(tmp_path) == tmp_path / "trajrl"


def test_release_version_reads_either_name(monkeypatch):
    monkeypatch.delenv("TRAJRL_VALIDATOR_VERSION", raising=False)
    monkeypatch.setenv("STATOR_VALIDATOR_VERSION", "9.9.9-image")
    assert release_version() == "9.9.9-image"


def test_verify_reads_the_new_master_variable(monkeypatch, capsys):
    from stator_validator import verify
    monkeypatch.delenv("TRAJRL_MASTER_HOTKEY", raising=False)
    monkeypatch.delenv("STATOR_MASTER_HOTKEY", raising=False)
    assert verify.main(["/nonexistent"]) != 0
    assert "STATOR_MASTER_HOTKEY" in capsys.readouterr().err
