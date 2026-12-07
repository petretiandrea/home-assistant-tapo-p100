import dataclasses
import logging

import aiohttp
from aiohttp import ClientSession
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from plugp100.common.credentials import AuthCredential
from plugp100.devices.factory import DeviceConnectConfiguration
from plugp100.discovery import DiscoveredDevice

from custom_components.tapo.const import CONF_HOST, CONF_PASSWORD, CONF_USERNAME

_LOGGER = logging.getLogger(__name__)


def create_aiohttp_session(hass: HomeAssistant) -> ClientSession:
    session = async_create_clientsession(
        hass, cookie_jar=aiohttp.CookieJar(unsafe=True, quote_cookie=False)
    )
    return session


def create_device_config(config: ConfigEntry) -> DeviceConnectConfiguration:
    credential = AuthCredential(
        config.data.get(CONF_USERNAME), config.data.get(CONF_PASSWORD)
    )
    host, port = get_host_port(config.data.get(CONF_HOST))
    return DeviceConnectConfiguration(host=host, port=port, credentials=credential)


def get_host_port(host_user_input: str) -> (str, int):
    if ":" in host_user_input:
        parts = host_user_input.split(":", 1)
        return parts[0], int(parts[1])
    return host_user_input, 80


def discovered_device_for_host(
    discovered_info: dict, host_user_input: str
) -> DiscoveredDevice:
    """Build a DiscoveredDevice whose IP follows the entry's configured host.

    The discovery info stored in the config entry is a snapshot taken when the
    device was first found. If the device later gets a new address, Home
    Assistant keeps the entry's host up to date, but the snapshot keeps the old
    IP. Connecting with the snapshot as-is would then keep targeting the old
    address, so the configured host takes precedence.
    """
    discovered_device = DiscoveredDevice.from_dict(discovered_info)
    host, _ = get_host_port(host_user_input)
    if host and host != discovered_device.ip:
        _LOGGER.debug(
            "Stored discovery IP %s differs from configured host %s, using host",
            discovered_device.ip,
            host,
        )
        discovered_device = dataclasses.replace(discovered_device, ip=host)
    return discovered_device
