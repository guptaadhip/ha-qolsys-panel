"""Utility functions for Qolsys Panel Integration."""

from __future__ import annotations

from homeassistant.components import network
from homeassistant.core import HomeAssistant


async def get_local_ip(
    hass: HomeAssistant, target_ip: str | None = None
) -> str:
    """Get Home Assistant local IPv4 address for reaching the Qolsys Panel."""
    if target_ip:
        source_ip = await network.async_get_source_ip(hass, target_ip=target_ip)
        if source_ip and source_ip != "127.0.0.1":
            return source_ip

    adapters = await network.async_get_adapters(hass)
    for adapter in adapters:
        if adapter["default"]:
            for ip_info in adapter["ipv4"]:
                if address := ip_info.get("address"):
                    return address

    return ""
