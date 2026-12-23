import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vlsm_calc import allocate_vlsm, hosts_to_prefix  # noqa: E402


def test_hosts_to_prefix_basic():
    assert hosts_to_prefix(2) == 30
    assert hosts_to_prefix(10) == 28
    assert hosts_to_prefix(60) == 26


def test_allocate_vlsm_order_and_non_overlapping():
    reqs = [("WAN", 2), ("LAN", 60), ("MGMT", 10)]
    result = allocate_vlsm("192.168.10.0/24", reqs)

    assert [r["name"] for r in result] == ["LAN", "MGMT", "WAN"]
    assert result[0]["cidr"] == "192.168.10.0/26"
    assert result[1]["cidr"] == "192.168.10.64/28"
    assert result[2]["cidr"] == "192.168.10.80/30"


def test_allocate_vlsm_raises_when_out_of_space():
    reqs = [("HUGE", 200), ("SECOND", 100)]
    with pytest.raises(ValueError, match="Brak miejsca"):
        allocate_vlsm("192.168.10.0/24", reqs)


def test_allocate_vlsm_rejects_duplicate_names():
    reqs = [("LAN", 20), ("LAN", 10)]
    with pytest.raises(ValueError, match="Duplikat"):
        allocate_vlsm("192.168.10.0/24", reqs)