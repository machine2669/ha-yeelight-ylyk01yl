"""Event entities, one per remote button."""

from __future__ import annotations

from homeassistant.components.event import EventDeviceClass, EventEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN, SIGNAL_BUTTON
from .parser import BUTTONS, PRESS_TYPES, ButtonPress


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Create the button event entities."""
    async_add_entities(
        YeelightRemoteButton(entry, button) for button in BUTTONS.values()
    )


class YeelightRemoteButton(EventEntity):
    """A button of the YLYK01YL remote."""

    _attr_has_entity_name = True
    _attr_should_poll = False
    _attr_device_class = EventDeviceClass.BUTTON
    _attr_event_types = list(PRESS_TYPES.values())

    def __init__(self, entry: ConfigEntry, button: str) -> None:
        """Initialize the entity."""
        address: str = entry.data[CONF_ADDRESS].upper()
        self._entry = entry
        self._button = button
        self._attr_translation_key = f"button_{button}"
        self._attr_unique_id = f"{address}_button_{button}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, address)},
            connections={(CONNECTION_BLUETOOTH, address)},
            name=entry.title,
            manufacturer="Yeelight",
            model="YLYK01YL",
        )

    async def async_added_to_hass(self) -> None:
        """Subscribe to decoded presses."""
        self.async_on_remove(
            async_dispatcher_connect(
                self.hass,
                SIGNAL_BUTTON.format(self._entry.entry_id),
                self._async_handle_press,
            )
        )

    @callback
    def _async_handle_press(self, press: ButtonPress) -> None:
        if press.button != self._button:
            return
        self._trigger_event(press.press_type, {"value": press.value})
        self.async_write_ha_state()
