# Yeelight YLYK01YL Remote (old firmware) for Home Assistant

Some Yeelight YLYK01YL Bluetooth remotes (6 buttons: On, Off, ☀, +, −, M)
ship with an old firmware that sends button presses in a MiBeacon frame with
version 0. The core **Xiaomi BLE** integration discovers these remotes but
ignores every press (`Device is using old data format, which is not
supported`), so no entities are ever created.

This integration decodes those frames locally and gives you:

- **6 event entities**, one per button (`on`, `off`, `brightness`, `plus`,
  `m`, `minus`), with event types `press`, `double_press`, `long_press`
  — usable in the automation editor.
- A bus event `yeelight_ylyk01yl_button` with `address`, `device_name`,
  `button`, `press_type`, `value`, `source`.

No cloud, no bindkey, no extra hardware: any Bluetooth adapter or
Bluetooth proxy (ESPHome, Android companion proxies, …) that Home Assistant
already uses will do. Repeated packets and packets heard by several receivers
are de-duplicated by the frame counter.

## Installation

1. HACS → ⋮ → **Custom repositories** → add
   `https://github.com/machine2669/ha-yeelight-ylyk01yl` (type: Integration).
2. Install **Yeelight YLYK01YL Remote** and restart Home Assistant.
3. Press a button on the remote. It shows up under **Settings → Devices &
   services → Discovered**; otherwise use **Add integration → Yeelight
   YLYK01YL Remote**.

If the core Xiaomi BLE integration already created an (empty) entry for the
remote, you can delete it.

## Example automation

```yaml
triggers:
  - trigger: state
    entity_id: event.yeelight_remote_1d38_button_plus
    not_from: unavailable
conditions:
  - condition: state
    entity_id: event.yeelight_remote_1d38_button_plus
    attribute: event_type
    state: long_press
actions:
  - action: media_player.volume_up
    target:
      entity_id: media_player.living_room_tv
```

## Remotes with newer firmware

Remotes that send MiBeacon V2/V3 frames are supported by the core Xiaomi BLE
integration — use that instead. A change to support V0 frames there as well
has been proposed upstream; once it is released, this integration is no
longer needed.

## Frame format

See [`parser.py`](custom_components/yeelight_ylyk01yl/parser.py).
