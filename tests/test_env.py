"""STATOR_* is read first; TRAJRL_* (the former name) is still read."""
from stator_validator.env import env, shadowed


def test_new_name_read():
    assert env("API", environ={"STATOR_API": "a"}) == "a"


def test_old_name_fallback():
    assert env("API", environ={"TRAJRL_API": "b"}) == "b"


def test_default():
    assert env("API", "d", environ={}) == "d"
    assert env("API", environ={}) is None


def test_both_set_new_wins_and_reports():
    e = {"STATOR_API": "a", "TRAJRL_API": "b", "STATOR_NETUID": "11", "TRAJRL_NETUID": "11"}
    assert env("API", environ=e) == "a"
    assert shadowed(e) == ["TRAJRL_API"]  # the same value in both is not reported


def test_empty_new_value_is_set():
    assert env("TEAM_KEYS", "x", environ={"STATOR_TEAM_KEYS": "", "TRAJRL_TEAM_KEYS": "k"}) == ""
