# bloodwyze: agent operating manual

`bloodwyze` controls Wyze lights and plugs from the command line and over MCP. It is written in
[Blood](https://github.com/anomalyco/blood) and speaks the cloud API the Wyze app uses, which
[wyze-sdk](https://github.com/shauntarves/wyze-sdk) reverse-engineered. Up to v0.4.0 it was `wyzectl`, in Python. heka uses it so its agents
can turn lights on and off, dim them and change their color, and switch plugs.

This repository is **public**. Everything in it, including issues, PRs, commit messages and test
fixtures, is read by strangers.

Read [docs/plan.md](docs/plan.md) before non-trivial work.

## Layout

| Path | What |
|---|---|
| `package.blood` | The package: compiler version, dependencies, what it may touch |
| `src/main.blood`, `src/cli.blood` | Entry point, command line, text and JSON output |
| `src/server.blood` | MCP server (stdio) over the same functions |
| `src/session.blood` | Credentials from the environment, the cached session (0600 file), sign-in, refresh on expiry (code 2001), login fallback |
| `src/http.blood` | The `Http` service and its `curl` layer |
| `src/devices.blood` | Device list, properties, name matching |
| `src/lights.blood` | Lights, groups, validation, the calls that change a light |
| `src/groups.blood` | Putting lights in groups and taking them out |
| `src/plugs.blood` | Plugs, and renaming a light, plug or camera |
| `src/md5.blood` | MD5 and HMAC-MD5, which Wyze's sign-in uses |
| `src/fake_tests.blood` | A fake Wyze for the tests. Made-up names and MACs only |

## Commands

Blood is pinned in `package.blood`. `blood toolchain install X.Y.Z` gets that version; it needs Clang 16+.
The language guide ships with it: `~/.blood/toolchains/vX.Y.Z/share/skill/SKILL.md`.

```bash
blood check && blood lint && blood test     # the PR gate; lint may leave advice
blood build -o bloodwyze                      # the program, about 1 MB
./bloodwyze --help
```

## Rules

- **Lights and plugs only.** bloodwyze changes lights (bulbs, strips, groups of them), turns plugs on
  and off, renames lights, plugs and cameras (the name only), and sorts lights into the app's groups.
  Nothing else. Cameras, locks, thermostats, vacuums and sensors show up in `devices` and nowhere else.
  Don't add controls for them without an issue that says so and the owner's agreement; a camera or lock
  control is a security decision, not a feature.
- **You have no Wyze account, and you don't need one.** Everything is built and tested against
  `src/fake_tests.blood`. Anything that needs a real account (checking a payload shape, a new device
  model) is a request to the owner: say exactly which read-only `bloodwyze` commands to run, and
  ask for the output with names and MACs redacted.
- **Never log, print or commit a credential or token.** That includes the session cache, API
  key, key ID, password, TOTP secret, and raw auth responses. Requests go to `curl` on its standard
  input for the same reason: a command line is readable by other users.
- **No real account data in the repo.** Fixtures, docs, issues and PRs use made-up names and MACs
  (`AAAA00000001`, `test@example.com`). Wyze's replies can hold the coordinates of the home
  (`device_positioning`): never print or copy one unread.
- **HTTPS stays in `curl`.** Blood's TLS and cryptography are unaudited and say not to use them in
  production, and these requests carry the login of a whole Wyze account. Don't switch to `http.tls`
  until that changes.
- **Validate before calling Wyze.** Ranges and model rules live in `validate`; a refused
  request must make no API call (tests assert this).
- **Blood is pre-alpha** and breaks things between versions. Bump `toolchain` in its own PR: read
  `blood guide upgrading`, run `blood rewrite --to X.Y.Z`, then `blood pkg update`.
- **Every change comes with a test** against the fake client.
- **Write like [Ghost](https://github.com/detroitpro/ghost) does** in the README and everything else people read: short, dry, a little
  dark, and true. Numbers come first and come from [docs/numbers.md](docs/numbers.md), measured, with what they were before. Say where
  the old version was better. The look is black and one red, and it drips.

## Workflow

Work happens in GitHub issues and pull requests on `detroitpro/bloodwyze`. One issue per bug or
feature; the PR closes it. CI (`.github/workflows/ci.yml`) must be green before merge. Releases
are tags `vX.Y.Z` with the version bumped in `package.blood` and `src/cli.blood`; pushing one builds
the Linux program and attaches it to the release (`.github/workflows/release.yml`).

Shared agent skills (Matt Pocock's engineering set, ponytail, council, discord-ask, here-now,
agentlog, forgejo-ci-logs, fleet-shared-files) come from heka's fleet skills, installed per user
on every agent host. This repository has no skill folders of its own.
