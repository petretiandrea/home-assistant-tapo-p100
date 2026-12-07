"""Tests for setup helpers."""

from custom_components.tapo.setup_helpers import discovered_device_for_host

DISCOVERED_INFO = {
    "device_id": "122cd64901c769091ed06a50afa87ad3",
    "device_model": "P100(UK)",
    "device_type": "SMART.TAPOPLUG",
    "factory_default": False,
    "hw_ver": None,
    "ip": "192.168.1.66",
    "is_support_iot_cloud": True,
    "mac": "54-AF-97-7A-0C-92",
    "mgt_encrypt_schm": {
        "encrypt_type": "KLAP",
        "http_port": 80,
        "is_support_https": False,
        "lv": 2,
    },
    "owner": "B8D8D66178E0446F84C83F51F06FE170",
}


def test_configured_host_overrides_stale_discovered_ip():
    device = discovered_device_for_host(DISCOVERED_INFO, "192.168.1.84")

    assert device.ip == "192.168.1.84"
    # Everything else from the stored discovery info is preserved
    assert device.mac == "54-AF-97-7A-0C-92"
    assert device.mgt_encrypt_schm.encrypt_type == "KLAP"


def test_host_with_port_uses_host_part_only():
    device = discovered_device_for_host(DISCOVERED_INFO, "192.168.1.84:80")

    assert device.ip == "192.168.1.84"


def test_matching_host_is_unchanged():
    device = discovered_device_for_host(DISCOVERED_INFO, "192.168.1.66")

    assert device.ip == "192.168.1.66"


def test_empty_host_keeps_discovered_ip():
    device = discovered_device_for_host(DISCOVERED_INFO, "")

    assert device.ip == "192.168.1.66"


def test_stored_discovery_info_is_not_mutated():
    discovered_device_for_host(DISCOVERED_INFO, "192.168.1.84")

    assert DISCOVERED_INFO["ip"] == "192.168.1.66"
