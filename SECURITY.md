# Security policy

Only the latest release (1.4.0) gets security patches. If you're on an older version, update first.

## Reporting a vulnerability

**Keep security reports private.** I prefer [GitHub Security Advisories](https://github.com/LxveAce/universal-flasher/security/advisories).
You can also email **lxveace@proton.me** with `[SECURITY] universal-flasher` in the subject.

Include what you found, how to reproduce it, and which version you're running. I'll acknowledge it within a couple days and try to get a patch out within two weeks for anything serious.

## What counts

Report bugs in this project's Python code, including command injection, path traversal in
logs or flashing, unsafe data handling, XSS and web UI access issues.

Report Marauder firmware bugs [upstream](https://github.com/justcallmekoko/ESP32Marauder).
I can't address third-party dependency bugs without a practical mitigation. Social engineering,
physical access to the ESP32 and attacks that require existing code execution on the host
are also outside this policy.

## A note about the web UI

The browser UI binds to `127.0.0.1:5000` by default: localhost only, no auth. That's intentional. If you pass `--host 0.0.0.0` to expose it on your LAN, anyone on the network can control the board. That's a documented tradeoff, not a vulnerability. If you need LAN access with auth, stick a reverse proxy in front of it.

## Disclosure

Please give me a heads-up before going public, ideally two weeks to patch the bug. I'll document the vulnerability in the release notes when the fix ships.
