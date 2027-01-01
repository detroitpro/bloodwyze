<p align="center"><img src="docs/icon.svg" alt="" width="96"></p>
<h1 align="center">bloodwyze</h1>
<p align="center">Your Wyze lights, from the terminal or from your AI agent.<br>
Free, open source, and written in <a href="https://github.com/anomalyco/blood">Blood</a>.</p>

```console
$ bloodwyze light set desk --color ff0000
Desk Lamp                 on     80%  #FF0000  [color]
```

| | |
|---|---|
| **3 seconds** | to ask 17 lights how they are. The version before this one, in Python, needed 19 |
| **2.8 MB** of memory | while it waits for your agent. It was 61 |
| **1.4 MB** on the disk | One file. It was 38 packages, and a Python to feed them |
| **0 cameras** it can look through | It can rename them. That's all, on purpose |

How we measured, and where the old one was better: [docs/numbers.md](docs/numbers.md).

## Get it

For Linux on x86-64, from the [latest release](https://github.com/detroitpro/bloodwyze/releases/latest):

```sh
curl -fLO https://github.com/detroitpro/bloodwyze/releases/latest/download/bloodwyze-linux-x86_64
curl -fLO https://github.com/detroitpro/bloodwyze/releases/latest/download/SHA256SUMS
sha256sum -c SHA256SUMS && install -Dm755 bloodwyze-linux-x86_64 ~/.local/bin/bloodwyze
```

Or draw your own, with Blood and Clang 16 or newer:

```sh
git clone https://github.com/detroitpro/bloodwyze && cd bloodwyze && blood build -o bloodwyze
```

Then tell it who you are. Wyze wants a key from its [developer console](https://developer-api-console.wyze.com/)
([how](https://support.wyze.com/hc/en-us/articles/16129834216731-Creating-an-API-Key)) and your login:

| Variable | What |
|---|---|
| `WYZE_EMAIL`, `WYZE_PASSWORD` | your Wyze login. If you sign in with Google, set a password first |
| `WYZE_KEY_ID`, `WYZE_API_KEY` | from the developer console. They die after a year |
| `WYZE_TOTP_KEY` | only with two-factor: the secret from your authenticator app |

`bloodwyze session check` says whether it worked.

## Use it

```sh
bloodwyze lights                                  # who's on
bloodwyze light off "Desk Lamp"
bloodwyze light set desk --brightness 40 --temp 2700
bloodwyze light set strip --color ff8800
bloodwyze group off "Living Room"                 # your rooms from the Wyze app
bloodwyze group add "Living Room" "Floor Lamp"    # moves in there, and out of where it was
bloodwyze plug on "Chair Light"
bloodwyze rename "Wyze Bulb 5" "Hallway Light"    # nobody is called Wyze Bulb 5
bloodwyze devices                                 # everything on the account
```

- **Names:** the whole name, or a part only one light has. `rename` wants the whole one.
- **Setting a light turns it on.** Brightness is 1 to 100. White bulbs take 2700 to 6500 K, color bulbs and strips 1800 to 6500 K or a color.
- **Scripts:** put `--json` anywhere.
- **Groups:** it moves lights between the groups you have. Making a group and burying one is still done in the Wyze app.
- **After a rename,** whoever knew the old name has to learn the new one. Alexa too.

## Give it to your agent

`bloodwyze mcp` is an MCP server, with the same variables as above:

```json
{ "mcpServers": { "wyze": { "command": "bloodwyze", "args": ["mcp"] } } }
```

"Warm white at 30% in the living room" works. So does "turn everything off", at any hour, so choose your agent well.

It can't open a lock or look through a camera. There's no command for it, so nobody can talk your agent into it.

## What it keeps

| Where | What |
|---|---|
| `~/.cache/bloodwyze/session.json` | the keys to your Wyze account, cameras and locks included, so it doesn't sign in every time. Only you can read it. Treat it like a password. `BLOODWYZE_CACHE` puts it somewhere else |

Nothing else, and it talks to nobody but Wyze. **To remove it:** `bloodwyze session forget`, then delete the program.

## Good to know

- **Blood is young,** and nobody has audited its encryption. So `curl` carries everything to Wyze, and gets your secrets where other
  users of the computer can't read them.
- **Wyze never promised us this.** There's no official way to control its lights. bloodwyze talks like the Wyze app does, as
  [wyze-sdk](https://github.com/shauntarves/wyze-sdk) found out. When Wyze changes that, the lights go out here until we fix it.
- **Coming from `wyzectl`?** Move `~/.cache/wyzectl/session.json` to `~/.cache/bloodwyze/` and you stay signed in. The old one is
  buried at [v0.4.0](https://github.com/detroitpro/bloodwyze/releases/tag/v0.4.0).

bloodwyze isn't connected with Wyze.

## Work on it

`blood check && blood lint && blood test`. The tests talk to a fake Wyze, so no real lights get hurt. [AGENTS.md](AGENTS.md) says what is
where and what not to touch.

[MIT](LICENSE)
