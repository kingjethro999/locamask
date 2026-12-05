# Limitations, ethics & assignment talking points

## What "location" means to a website

Sites estimate/collected location from several signals:

| Signal | LocaMask masks it? |
|---|---|
| `navigator.geolocation` (GPS/Wi-Fi fix, needs permission) | ✅ extension override |
| IP-address geolocation (ISP/city database) | ❌ needs a VPN/proxy — LocaMask has no server |
| Timezone / language / locale | ❌ not changed (visible mismatch risk) |
| Latency triangulation, account/historical data | ❌ out of scope |
| Local apps asking LocaMask (`/location`) | ✅ localhost JSON server |

Honest demos should say: "reported location masked; network location not."

## Detection & robustness

A determined site can cross-check signals (IP country vs GPS country,
timezone vs longitude) or use hardened pages where injection fails. That
is expected: LocaMask is a transparency/consent tool for your *reported*
position, not an anti-forensics suite. Never use it to deceive others,
evade law, fake presence for work/exams, or violate a service's terms.

## Privacy benefits (the educational point)

- **Data minimisation:** sites get a coarse, chosen position instead of a
  precise live fix — the same reason browsers gate geolocation behind
  permission prompts and offer approximate location.
- **Local-first:** no account, no server, no telemetry, `0600` files,
  localhost-only API — your presets/history never leave the machine.
- **Reversibility:** toggle off and the real fix passes through untouched;
  history makes every change auditable (`locamask history`).

## Legitimate uses

Developer testing (geo features, regional content), privacy hygiene,
classroom demonstration of how geolocation works, choosing which coarse
area a site may know about.

## Future work (natural next steps for a viva/extension)

1. Optional **local proxy** mode (with user-installed CA) to strip/rewrite
   headers — still cannot change IP geolocation without a remote exit node.
2. **VPN exit node** deployment to also mask IP geolocation (server cost +
   legal/ToS considerations — why this project deliberately omits it).
3. Android **mock-location** provider + iOS cannot mock — platform limits.
4. Timezone/locale coherence presets derived from chosen coordinates.
5. Content-filtered demo page showing "what sites see" before/after.
