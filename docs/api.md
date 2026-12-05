# Interfaces: HTTP API, export format, extension settings

## Localhost HTTP API (`locamask serve`, default port 8765)

Binds `127.0.0.1` only. All responses `application/json`, `Cache-Control: no-store`.

### `GET /health`
```json
{"status": "ok", "service": "locamask"}
```

### `GET /location`
```json
{
  "enabled": true, "masked": true, "profile_name": "school-gate",
  "latitude": 8.84979, "longitude": 7.87825, "accuracy_m": 25.0,
  "updated_at": "2026-12-05T22:44:31+00:00",
  "note": "Coordinates are the masked location when enabled; IP-based geolocation is NOT affected."
}
```
When the mask is off, `enabled`/`masked` are `false` and coordinates are the
last set ones (or `null` before anything was set) — check `enabled` first.

### `GET /presets` → `{"presets": [ {name, latitude, longitude, note, builtin}, … ]}`
### `GET /history?limit=20` → `{"history": [ … newest first … ]}`
### anything else → `404 {"error": "not found", "routes": […]}`
### no other methods; non-localhost binds are refused in code.

## Export/import format (`locamask export`)
```json
{"format": "locamask-export", "version": "0.9.1",
 "profiles": [{"name": "mine", "latitude": 8.85, "longitude": 7.91, "note": "", "builtin": false}],
 "state": {"enabled": true, "profile_name": "school-gate", "latitude": 8.84979, "longitude": 7.87825, "accuracy_m": 25.0, "updated_at": "…"}}
```
Import skips built-in profiles and validates every coordinate.

## Extension settings (`chrome.storage.local`)
Keys: `enabled` (bool), `latitude`, `longitude`, `accuracy_m`,
`profile_name`. `page.js` consumes exactly these via `window.__LOCAMASK__`.
