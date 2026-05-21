import json
from pathlib import Path
import pytest

from rotation_pick import pick_domain


def test_pick_first_domain_when_last_index_negative(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": -1, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "fintech", "index": 0}


def test_pick_wraps_around(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": 3, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "fintech", "index": 0}


def test_pick_advances_index(tmp_path):
    state = tmp_path / "rotation-state.json"
    state.write_text(json.dumps({"last_index": 1, "last_run_at": None, "last_advance_at": None}))
    config = tmp_path / "rotation.yml"
    config.write_text("order: [fintech, legal, smb, devtools]\n")

    result = pick_domain(state, config)

    assert result == {"domain": "smb", "index": 2}
