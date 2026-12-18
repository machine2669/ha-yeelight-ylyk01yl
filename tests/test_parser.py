"""Tests for the YLYK01YL frame decoder (no Home Assistant needed)."""

import importlib.util
import sys
from pathlib import Path

_PATH = (
    Path(__file__).parents[1] / "custom_components" / "yeelight_ylyk01yl" / "parser.py"
)
_spec = importlib.util.spec_from_file_location("ylyk_parser", _PATH)
parser = importlib.util.module_from_spec(_spec)
sys.modules["ylyk_parser"] = parser
_spec.loader.exec_module(parser)

UUID = parser.FE95_UUID


def sd(hexstr: str) -> dict[str, bytes]:
    return {UUID: bytes.fromhex(hexstr)}


def test_press_m():
    press = parser.decode(sd("5001530136381dce38c1a4011003040000"))
    assert press == parser.ButtonPress(
        counter=0x36, button="m", press_type="press", value=0
    )


def test_press_plus_and_on():
    assert parser.decode(sd("500153013e381dce38c1a4011003030000")).button == "plus"
    assert parser.decode(sd("5001530137381dce38c1a4011003000000")).button == "on"


def test_long_press():
    press = parser.decode(sd("5001530140381dce38c1a4011003050002"))
    assert press.button == "minus"
    assert press.press_type == "long_press"


def test_frame_version_zero():
    assert parser.frame_version(bytes.fromhex("5001530136")) == 0


def test_detection():
    assert parser.is_legacy_ylyk01yl(sd("5001530136381dce38c1a4"))
    # other product id
    assert not parser.is_legacy_ylyk01yl(sd("5001aa0136381dce38c1a4"))
    # encrypted frame
    assert not parser.is_legacy_ylyk01yl(sd("5801530136381dce38c1a4"))
    assert not parser.is_legacy_ylyk01yl({})
    # short idle frame (header only)
    assert parser.is_legacy_ylyk01yl(sd("1001530136"))
    # V3 frame -> core Xiaomi BLE
    assert not parser.is_legacy_ylyk01yl(sd("5030530136381dce38c1a4"))


def test_ignored_frames():
    # idle frame without object
    assert parser.decode(sd("1001530136381dce38c1a4")) is None
    # other object id
    assert parser.decode(sd("5001530136381dce38c1a40d1004000000")) is None
    # unknown button
    assert parser.decode(sd("5001530136381dce38c1a4011003090000")) is None
