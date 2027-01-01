# Plan

## Why

The owner's lights are Wyze bulbs (white and color). We want agents to control them ("warm white
at 30% in the living room") without the Wyze app, and nothing else on the account. Wyze has no
public device API: its developer console only issues an API key for logging in. Community
libraries use the app's private API. The available MCP servers wrap a personal fork of an older
wyze-sdk and expose cameras and locks too, so we built a small tool on the main wyze-sdk that
exposes lights only. Since v0.5.0 it is written in Blood and no longer uses wyze-sdk.

## v0.1.0

- Session: env credentials, cached tokens (0600), refresh on code 2001, login fallback.
- Lights: list with state, get, on/off, brightness, color temperature, color; validation by model
  (white bulbs 2700-6500 K and no color; color bulbs and strips 1800-6500 K or hex color).
- Groups: read from the app's `device_group_list`, act on the lights in a group.
- Read-only device list.
- CLI and MCP server (stdio) over the same functions.

## Not verified yet

Built and tested against a fake client only. Before relying on these, confirm against a real
account:

1. **Light strips.** Color and temperature go through wyze-sdk's mesh path; check a strip really
   changes.
2. **Color Bulb v2 (`HL_A19C2`).** wyze-sdk 2.3.9 doesn't list it; bloodwyze registers it as a mesh
   bulb (same family as BR30). Check on/off, brightness and color actually take effect.

## Verified against a real account (v0.1.0, 2026-10-20)

- Login with API key, email and password; session cache and reuse.
- Device list; light state for white (`HL_HWB2`), BR30 color (`HL_BR30C`) and A19 color
  (`WLPA19C`) bulbs.
- Groups: `device_group_list` entries have `group_name` and `device_list` of `{device_mac}`.
- Found: `HL_A19C2` color bulbs missing from the light list (fixed in v0.1.1).
- Changes on BR30 color bulbs (`HL_BR30C`): on/off, brightness, color; ~0.3 s per command; the state
  read right after a change is already current.
- Still unverified live: color temperature, white bulbs, plugs.

## v0.2.0

- Plugs: list with state, on/off (indoor `WLPP1CFH`/`WLPP1`, outdoor `WLPPO`/`WLPPO-SUB`). The owner
  asked for it: two of their plugs power lamps. No timers, away mode or usage records.

## v0.3.0

- Rename a light or plug (`rename.py`). wyze-sdk has no call for it. Found by trial against a real
  account (2026-12-31): POST `/app/device/set_device_info` with `device_mac`, `device_model` and
  `device_nickname`. Sending `nickname` instead gets SUCCESS and changes nothing, and the
  `set_device_Info` spelling used by docker-wyze-bridge now returns HTTP 500.
- Verified live on one color bulb (`HL_A19C2`, offline at the time): renamed and restored, no other
  device or detail changed. Not yet verified: white bulbs, plugs.
- Color Bulb v2 (`HL_A19C2`): on, brightness, color and color temperature verified live the same day.

## v0.4.0

- `rename` also takes cameras (device type `Camera`), at the owner's request. Only the name; there are
  still no camera controls. Not yet verified on a real camera.

## v0.5.0: rewritten in Blood

The owner asked for it, and for the new name: the project and program were `wyze` and `wyzectl` until
then. Same commands, output, MCP tools and session format as v0.4.0. Both versions ran
105 command lines and 20 MCP calls against one fake Wyze; output, exit codes and what they send match,
except:

- **Light strips get their color.** wyze-sdk drops it when it sets the color mode, so on an `HL_LSL`
  the old version only switched to color mode. Still not checked on a real strip.
- **Fewer requests.** The device list is downloaded once per command, not once per light, and requests
  share a connection.
- **New names:** `BLOODWYZE_CACHE`, and the session is in `~/.cache/bloodwyze/session.json`.
- **No codes by text message.** An authenticator app still works.
- Error wording for bad command lines, and exit code 1 instead of 2 when Wyze ignores a rename.

Checked on a real account (2026-12-31): devices, lights, groups and plugs read the same as with v0.4.0
(lights in 3 s instead of 19), and setting brightness on a color and a white bulb succeeds.

HTTPS goes through `curl`, because Blood's TLS is unaudited. MD5 is ours (`src/md5.blood`): Blood has none.

## v0.5.1

- The state printed after a change is the new one. v0.5.0 was fast enough to read a light before Wyze
  reported the change, and printed the old brightness (seen on a real bulb, 2026-12-31). It now looks
  again for up to 5 seconds.

## v0.6.0

- `group add` and `group remove`, and the MCP tools `add_to_group` and `remove_from_group`. Adding a light
  takes it out of the group it was in. wyze-sdk has no call for it. Found by trial on a temporary group
  (2026-12-31): POST `/app/v2/device_group/set` with the group's own fields and the whole `device_list`, each
  member with `device_mac` and `product_model`. Without the model Wyze answers HTTP 500, and it doesn't
  notice a wrong one.
- `add` and `delete` exist too, for whole groups. Not built: making and deleting groups stays in the app.
- Don't use `device_group/get`. It answers with the coordinates of the home.

## Later

- Scenes (save and restore the state of a group).
- Effects on light strips (see `set_effect` in wyze-sdk).
- A smoke test the owner can run read-only (`bloodwyze --json lights`, redacted).
