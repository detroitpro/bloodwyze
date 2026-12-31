# bloodwyze

Control Wyze lights and plugs from the command line, or from an AI agent over MCP.

`bloodwyze` covers **lights and plugs**: Wyze bulbs (white and color) and light strips, the rooms
and groups you set up in the Wyze app, and plug on/off (indoor plugs and the outdoor plug's
sockets). It can rename those and cameras, and list every device on the account. There are no
camera, lock or other device controls, on purpose.

It is written in [Blood](https://github.com/anomalyco/blood) and uses the same cloud API as the
Wyze app, as worked out by [wyze-sdk](https://github.com/shauntarves/wyze-sdk). That API is not
publicly documented, so Wyze can change it at any time; when it does, this tool breaks until it is
fixed here.

## Install

Linux x86-64: download `bloodwyze-linux-x86_64` from the
[latest release](https://github.com/detroitpro/bloodwyze/releases/latest), check it against
`SHA256SUMS`, make it executable and put it on your `PATH`. It needs `curl`.

From source, with [Blood](https://github.com/anomalyco/blood) and Clang 16+:

```bash
git clone https://github.com/detroitpro/bloodwyze && cd wyze
blood build -o bloodwyze
```

Up to v0.4.0 this was `wyzectl`, a Python package:
`uv tool install git+https://github.com/detroitpro/bloodwyze@v0.4.0`. Both keep the session in the same
file, so switching doesn't need a new login; that is why its path still says `wyzectl`.

## Credentials

Create an API key at the [Wyze Developer API Console](https://developer-api-console.wyze.com/)
([Wyze's instructions](https://support.wyze.com/hc/en-us/articles/16129834216731-Creating-an-API-Key)),
then set:

| Variable | What |
|---|---|
| `WYZE_EMAIL`, `WYZE_PASSWORD` | Your Wyze account login |
| `WYZE_KEY_ID`, `WYZE_API_KEY` | From the developer console (one key per account, valid one year) |
| `WYZE_TOTP_KEY` | Optional: the authenticator-app secret, if your account uses two-factor. Codes by text message aren't supported |

Wyze rate-limits logins, so `bloodwyze` caches the session (access and refresh tokens) in
`$XDG_CACHE_HOME/wyzectl/session.json` (mode `600`; override with `WYZECTL_CACHE`). It refreshes
an expired token and logs in again only when the refresh token has expired too. Treat that file
like a password: it controls your Wyze account.

## Use

```bash
bloodwyze devices                                   # everything on the account (read-only)
bloodwyze lights                                    # every light with on/off, brightness, color
bloodwyze groups                                    # rooms/groups from the Wyze app
bloodwyze light on "Desk Lamp"
bloodwyze light set desk --brightness 40 --temp 2700
bloodwyze light set "Office Strip" --color ff8800
bloodwyze group off "Living Room"
bloodwyze plugs                                     # plugs with on/off state
bloodwyze plug on "Chair Light"
bloodwyze rename "Wyze Bulb 5" "Hallway Light"       # a light, plug or camera
bloodwyze --json lights
bloodwyze session check                             # is the login working?
```

Names match exactly (case-insensitive) first, then by a unique part of the name. Setting
brightness, temperature or color also turns the light on. Ranges: brightness 1-100; white bulbs
2700-6500 K; color bulbs and strips 1800-6500 K or a hex color.

`rename` needs the current name in full (or the MAC) and refuses a name another device already has.
Voice assistants and scripts that use the old name need updating.

## MCP

`bloodwyze mcp` runs an MCP server on stdio with tools `list_devices`, `list_lights`, `list_groups`,
`get_light`, `set_light`, `set_group`, `list_plugs`, `get_plug`, `set_plug` and `rename_device`.
Example client config:

```json
{
  "mcpServers": {
    "wyze": { "command": "bloodwyze", "args": ["mcp"] }
  }
}
```

The server needs the same environment variables. Agents can change your lights with it; that's
the point, and it's also why nothing else is exposed.

## Security

Blood's own TLS is unaudited, so `bloodwyze` runs the system's `curl` for every request and hands it
the request on standard input, where other users of the machine can't read it.

## Develop

```bash
blood check && blood lint
blood test
```

Tests run against a fake Wyze; they never touch a real account.

## License

MIT
