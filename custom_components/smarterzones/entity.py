"""Shared entity base and device helpers for SmarterZones."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import Entity

from .const import (
    CONF_ZONE_ID,
    CONF_ZONE_NAME,
    DOMAIN,
    HUB_MODEL,
    MANUFACTURER,
    ZONE_MODEL,
)


def hub_device_info(entry_id: str, title: str) -> DeviceInfo:
    """Device info for the top-level controller device."""
    return DeviceInfo(
        identifiers={(DOMAIN, entry_id)},
        name=title,
        manufacturer=MANUFACTURER,
        model=HUB_MODEL,
        entry_type=None,
    )


def _links_by_device_id() -> bool:
    """True on Home Assistant versions that link devices by registry id (2026.12+)."""
    return "via_device_id" in getattr(DeviceInfo, "__dataclass_fields__", {})


def zone_device_info(
    entry_id: str, zone: dict, hub_device_id: str | None = None
) -> DeviceInfo:
    """Device info for a single zone, linked under the controller device.

    Newer Home Assistant links a device to its parent by the parent's registry
    id and refuses the old ``via_device`` form, so use whichever this version
    expects.
    """
    info = {
        "identifiers": {(DOMAIN, f"{entry_id}_{zone[CONF_ZONE_ID]}")},
        "name": zone[CONF_ZONE_NAME],
        "manufacturer": MANUFACTURER,
        "model": ZONE_MODEL,
    }
    if _links_by_device_id():
        if hub_device_id:
            info["via_device_id"] = hub_device_id
    else:
        info["via_device"] = (DOMAIN, entry_id)
    return DeviceInfo(**info)


class SmarterZonesZoneEntity(Entity):
    """Base class for entities that belong to a zone sub-device."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, manager, entry_id: str, zone: dict, key: str) -> None:
        self._manager = manager
        self._entry_id = entry_id
        self._zone_id = zone[CONF_ZONE_ID]
        self._attr_unique_id = f"{entry_id}_{self._zone_id}_{key}"
        self._attr_device_info = zone_device_info(
            entry_id, zone, getattr(manager, "hub_device_id", None)
        )

    @property
    def _zone(self) -> dict | None:
        """Return the live zone config (may be None if it was removed)."""
        return self._manager.get_zone(self._zone_id)

    @property
    def _zone_name(self) -> str:
        """The zone's name, for log messages."""
        zone = self._zone
        return zone.get(CONF_ZONE_NAME, self._zone_id) if zone else self._zone_id
