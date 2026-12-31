"""Rename a light, plug or camera, as in the Wyze app. Locks and the rest are refused.

wyze-sdk has no call for this, so the request is made here through its API client. Only the name
is sent; Wyze leaves the device's other details alone. Wyze answers SUCCESS even to a field it
ignores (``nickname``, the name it uses when reading), so the new name is always read back.
"""

from __future__ import annotations

import time

from wyzectl.lights import Device, LightError, Lights, resolve
from wyzectl.plugs import Plugs
from wyzectl.session import Session

SET_DEVICE_INFO = "/app/device/set_device_info"
SV_SET_DEVICE_INFO = "e8e1db44128f4e31a2047a8f5f80b2bd"
MAX_NAME = 64  # our own sanity limit; Wyze's isn't documented


def rename(session: Session, name: str, new_name: str) -> Device:
    """Rename the light, plug or camera called ``name`` (its full name or MAC)."""
    new = new_name.strip()
    if not new or len(new) > MAX_NAME or not new.isprintable():
        raise LightError(f"a name is 1-{MAX_NAME} printable characters")

    devices = Lights(session).devices()
    allowed = {x.mac for x in Lights(session).list(state=False)}
    allowed |= {x.mac for x in Plugs(session).list(state=False)}
    allowed |= {d.mac for d in devices if d.type == "Camera"}
    want = name.strip().lower()
    # No partial matches here: a rename that hits the wrong device is confusing to undo.
    found = [d for d in devices if want in (d.name.lower(), d.mac.lower())]
    if not found:
        raise LightError(f"no device is called exactly {name!r}")
    device = resolve(name, found)
    if device.mac not in allowed:
        raise LightError(f"{device.name} is not a light, plug or camera; rename it in the Wyze app")
    if any(d.name.lower() == new.lower() for d in devices if d.mac != device.mac):
        raise LightError(f"another device is already called {new!r}")

    body = {
        "device_mac": device.mac,
        "device_model": device.model,
        "device_nickname": new,
        "sv": SV_SET_DEVICE_INFO,
    }
    session.call(lambda c: c._api_client().api_call(SET_DEVICE_INFO, json=dict(body)))
    for wait in (0, 1, 2):
        time.sleep(wait)
        for d in Lights(session).devices():
            if d.mac == device.mac and d.name == new:
                return d
    raise LightError(f"Wyze accepted the rename but still shows {device.name!r}")
