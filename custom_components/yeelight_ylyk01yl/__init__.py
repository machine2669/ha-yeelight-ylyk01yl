"""Yeelight YLYK01YL Bluetooth remote (old firmware) for Home Assistant.

Old-firmware YLYK01YL remotes send MiBeacon frames with version 0, which the
core Xiaomi BLE integration ignores. This integration decodes them and
exposes one event entity per button, plus a `yeelight_ylyk01yl_button` bus
event.
"""

from __future__ import annotations

import logging
import time

from homeassistant.components import bluetooth
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .const import EVENT_BUS, SIGNAL_BUTTON
from .parser import decode

_LOGGER = logging.getLogger(__name__)

PLATFORMS: list[Platform] = [Platform.EVENT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up a remote from a config entry."""
    address: str = entry.data[CONF_ADDRESS].upper()
    last_counter: list[int | None] = [None]
    # async_register_callback replays the last stored advertisement; ignore
    # anything received before setup so an old press is not fired again.
    setup_time = time.monotonic()

    @callback
    def _async_on_advertisement(
        service_info: bluetooth.BluetoothServiceInfoBleak,
        change: bluetooth.BluetoothChange,
    ) -> None:
        if service_info.time < setup_time:
            return
        press = decode(service_info.service_data)
        if press is None:
            return
        # Each press is repeated a few times and may be heard by several
        # receivers; the frame counter identifies it.
        if press.counter == last_counter[0]:
            return
        last_counter[0] = press.counter
        _LOGGER.debug("%s: %s (via %s)", address, press, service_info.source)
        async_dispatcher_send(hass, SIGNAL_BUTTON.format(entry.entry_id), press)
        hass.bus.async_fire(
            EVENT_BUS,
            {
                "address": address,
                "device_name": entry.title,
                "button": press.button,
                "press_type": press.press_type,
                "value": press.value,
                "source": service_info.source,
            },
        )

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(
        bluetooth.async_register_callback(
            hass,
            _async_on_advertisement,
            bluetooth.BluetoothCallbackMatcher(address=address, connectable=False),
            bluetooth.BluetoothScanningMode.PASSIVE,
        )
    )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
