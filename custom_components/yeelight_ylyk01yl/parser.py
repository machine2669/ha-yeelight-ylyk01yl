"""Decoder for YLYK01YL MiBeacon frames (old firmware, frame version 0/1).

Frame (service data UUID 0xFE95), unencrypted, MAC and object included:

    bytes 0-1  frame control (little endian, version in the top 4 bits)
    bytes 2-3  product id 0x0153 (little endian)
    byte  4    frame counter
    bytes 5-10 MAC address (reversed)
    bytes 11-12 object id 0x1001 (button)
    byte  13   object length (3)
    byte  14   button   (0 on, 1 off, 2 brightness/sun, 3 plus, 4 M, 5 minus)
    byte  15   value
    byte  16   press type (0 press, 1 double press, 2 long press)
"""

from __future__ import annotations

from dataclasses import dataclass

FE95_UUID = "0000fe95-0000-1000-8000-00805f9b34fb"
PRODUCT_ID = 0x0153
OBJ_BUTTON = b"\x01\x10\x03"

BUTTONS: dict[int, str] = {
    0: "on",
    1: "off",
    2: "brightness",
    3: "plus",
    4: "m",
    5: "minus",
}
PRESS_TYPES: dict[int, str] = {0: "press", 1: "double_press", 2: "long_press"}


@dataclass(frozen=True)
class ButtonPress:
    """A decoded button press."""

    counter: int
    button: str
    press_type: str
    value: int


def _frame_ok(data: bytes | None) -> bool:
    # Idle frames are only 5 bytes long (no MAC, no object), so only the
    # header is checked here.
    if not data or len(data) < 5:
        return False
    frctrl = data[0] | (data[1] << 8)
    if frctrl & 0x08:  # encrypted -> not handled here
        return False
    if frctrl >> 12 >= 2:  # V2+ frames are handled by the core Xiaomi BLE
        return False
    return (data[2] | (data[3] << 8)) == PRODUCT_ID


def is_legacy_ylyk01yl(service_data: dict[str, bytes]) -> bool:
    """Return True if the service data comes from a YLYK01YL remote."""
    return _frame_ok(service_data.get(FE95_UUID))


def frame_version(data: bytes) -> int:
    """Return the MiBeacon frame version."""
    return (data[0] | (data[1] << 8)) >> 12


def decode(service_data: dict[str, bytes]) -> ButtonPress | None:
    """Decode a button press, or None if the frame carries none."""
    data = service_data.get(FE95_UUID)
    if not _frame_ok(data) or data is None or len(data) < 17:
        return None
    if data[11:14] != OBJ_BUTTON:
        return None
    button_id, value, press_id = data[14], data[15], data[16]
    if button_id not in BUTTONS or press_id not in PRESS_TYPES:
        return None
    return ButtonPress(
        counter=data[4],
        button=BUTTONS[button_id],
        press_type=PRESS_TYPES[press_id],
        value=value,
    )
