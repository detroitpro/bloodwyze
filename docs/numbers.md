# Numbers

What bloodwyze costs, next to the version before it: v0.4.0, called `wyzectl` and written in Python. The README takes its numbers from
here. A number without a way to measure it again doesn't belong here.

Measured on December 31, 2026.

| Say | Exactly | The Python version |
|---|---|---|
| **3 seconds for 17 lights** | 3.0 s for `bloodwyze --json lights` on a real account | 18.6 s: it downloaded the list of devices again for every light |
| **2.8 MB of memory while it waits** | `bloodwyze mcp`, idle, after listing its tools. While it talks to Wyze, `curl` runs too | 61 to 69 MB |
| **1.4 MB on the disk** | 1,354,480 bytes, one file. It needs `curl`, which most computers have | 39 MB in 38 packages, plus Python itself |
| **Starts in under a millisecond** | 0.7 ms for `--version`, the middle one of 15 | 183 ms |

Memory, disk and start: v0.5.1 on an Intel N100, a small and slow processor. The lights: v0.5.0 on another computer, **one run each, the
old version first**, so take it as "a lot faster", not as 6.2 times.

## Where the old one was better

- **Lines of code.** 1,421 against 840, without tests. The old one had wyze-sdk do the talking; this one does it itself.
- **Where it runs.** Python runs nearly everywhere. The program we build is for Linux on x86-64.
- **Codes by text message** for two-factor sign-in. They're gone. An authenticator app still works.

## Don't say

- **"Secure because it's written in Blood."** Blood's encryption hasn't been audited, which is why `curl` does that part.
- **Anything about light strips.** Nobody has tried it on a real one.

## Measure again

```sh
time bloodwyze --json lights > /dev/null
stat -c %s "$(command -v bloodwyze)"

# memory while it waits for an agent
mkfifo /tmp/in; bloodwyze mcp < /tmp/in & exec 3> /tmp/in
sleep 1; grep VmRSS /proc/$!/status; exec 3>&-; rm /tmp/in
```
