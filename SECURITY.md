# Security policy

## Scope / threat model

LocaMask runs locally: it stores profiles in your user config dir (0600),
serves JSON on `127.0.0.1` only, and overrides browser geolocation via a
local extension. It makes **no network calls and has no telemetry**.
It does **not** hide IP-based geolocation — use a VPN/proxy for that.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private vulnerability
reporting ("Report a vulnerability" under the repo's Security tab), or email
the maintainer (see the GitHub profile). Include steps to reproduce and impact.
We aim to acknowledge within 7 days.

## Supported versions

Only the latest `main` is supported (educational project), on Python
>= 3.10. Fixes land as normal commits on `main`.
