"""Tests for the Qolsys Panel utilities."""

from unittest.mock import AsyncMock, patch

from custom_components.qolsys_panel.utils import get_local_ip
from homeassistant.core import HomeAssistant

ADAPTERS_PATH = "custom_components.qolsys_panel.utils.network.async_get_adapters"
SOURCE_IP_PATH = "custom_components.qolsys_panel.utils.network.async_get_source_ip"


async def test_get_local_ip_returns_default_adapter(hass: HomeAssistant) -> None:
    """The default adapter's first IPv4 address is returned."""
    adapters = [
        {"default": False, "ipv4": [{"address": "10.0.0.1"}]},
        {
            "default": True,
            "ipv4": [{"address": "192.168.1.9"}, {"address": "192.168.1.10"}],
        },
    ]
    with patch(ADAPTERS_PATH, AsyncMock(return_value=adapters)):
        assert await get_local_ip(hass) == "192.168.1.9"


async def test_get_local_ip_no_default_adapter(hass: HomeAssistant) -> None:
    """With no default adapter, an empty string is returned."""
    adapters = [{"default": False, "ipv4": [{"address": "10.0.0.1"}]}]
    with patch(ADAPTERS_PATH, AsyncMock(return_value=adapters)):
        assert await get_local_ip(hass) == ""


async def test_get_local_ip_prefers_source_ip_for_target(hass: HomeAssistant) -> None:
    """When target_ip is provided, async_get_source_ip selects the routed interface."""
    with patch(SOURCE_IP_PATH, AsyncMock(return_value="10.20.0.5")) as mock_source:
        assert await get_local_ip(hass, target_ip="10.20.0.50") == "10.20.0.5"
        mock_source.assert_awaited_once_with(hass, target_ip="10.20.0.50")


async def test_get_local_ip_falls_back_when_source_ip_is_loopback(
    hass: HomeAssistant,
) -> None:
    """Loopback source IP falls back to the default adapter's IPv4 address."""
    adapters = [{"default": True, "ipv4": [{"address": "192.168.1.9"}]}]
    with (
        patch(SOURCE_IP_PATH, AsyncMock(return_value="127.0.0.1")),
        patch(ADAPTERS_PATH, AsyncMock(return_value=adapters)),
    ):
        assert await get_local_ip(hass, target_ip="192.168.1.50") == "192.168.1.9"
