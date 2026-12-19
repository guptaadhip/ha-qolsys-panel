"""Support for Qolsys Locks."""

from __future__ import annotations

from typing import Any

from qolsys_controller import qolsys_controller
from qolsys_controller.automation.service_lock import LockService
from qolsys_controller.errors import CommandExecutionError, QolsysOperationError

from homeassistant.components.lock import LockEntity, LockEntityFeature
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryError, HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import DOMAIN
from .entity import QolsysAutomationDeviceEntity
from .types import QolsysPanelConfigEntry

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: QolsysPanelConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    QolsysPanel = config_entry.runtime_data
    if (unique_id := config_entry.unique_id) is None:
        raise ConfigEntryError(
            translation_domain=DOMAIN, translation_key="missing_unique_id"
        )

    entities: list[LockEntity] = []

    # Append Automation Device Locks
    for device in QolsysPanel.state.automation_devices:
        for service in device.service_get_protocol(LockService):  # type: ignore[type-abstract]
            entities.append(
                AutomationDeviceLock(
                    QolsysPanel,
                    device.virtual_node_id,
                    service.endpoint,
                    unique_id,
                )
            )

    async_add_entities(entities)


class AutomationDeviceLock(QolsysAutomationDeviceEntity, LockEntity):
    """Automation Device Lock Entity."""

    def __init__(
        self,
        QolsysPanel: qolsys_controller,
        virtual_node_id: str,
        endpoint: int,
        unique_id: str,
    ) -> None:
        super().__init__(QolsysPanel, virtual_node_id, unique_id)
        self._attr_unique_id = f"{self._autdev_unique_id}_lock{endpoint}"
        service = self._autdev.service_get(LockService, endpoint)  # type: ignore[type-abstract]
        assert service is not None
        self._service: LockService = service
        if endpoint == 0:
            self._attr_name = None
        else:
            self._attr_translation_key = "lock_endpoint"
            self._attr_translation_placeholders = {"endpoint": str(endpoint)}

        self._attr_supported_features = LockEntityFeature(0)
        if self._service.supports_open():
            self._attr_supported_features |= LockEntityFeature.OPEN

    @property
    def is_locked(self) -> bool:
        return self._service.is_locked

    @property
    def is_locking(self) -> bool:
        return self._service.is_locking

    @property
    def is_unlocking(self) -> bool:
        return self._service.is_unlocking

    @property
    def is_jammed(self) -> bool:
        return self._service.is_jammed

    @property
    def is_opening(self) -> bool:
        return self._service.is_opening

    @property
    def is_open(self) -> bool:
        return self._service.is_open

    async def async_lock(self, **kwargs: Any) -> None:
        try:
            await self._service.lock()
        except (CommandExecutionError, QolsysOperationError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"error": str(err)},
            ) from err

    async def async_unlock(self, **kwargs: Any) -> None:
        try:
            await self._service.unlock()
        except (CommandExecutionError, QolsysOperationError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"error": str(err)},
            ) from err

    async def async_open(self, **kwargs: Any) -> None:
        try:
            await self._service.open()
        except (CommandExecutionError, QolsysOperationError) as err:
            raise HomeAssistantError(
                translation_domain=DOMAIN,
                translation_key="command_failed",
                translation_placeholders={"error": str(err)},
            ) from err
