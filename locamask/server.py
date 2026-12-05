"""Localhost-only JSON server for local apps: GET /health /location /presets /history."""
from __future__ import annotations
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from .errors import ValidationError
from . import profiles as profiles_mod
from .state import StateStore

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

def location_payload(state) -> dict:
    return {
        "enabled": state.enabled,
        "masked": state.enabled,
        "profile_name": state.profile_name,
        "latitude": state.latitude,
        "longitude": state.longitude,
        "accuracy_m": state.accuracy_m,
        "updated_at": state.updated_at,
        "note": "Coordinates are the masked location when enabled; IP-based geolocation is NOT affected.",
    }

def make_handler(store: StateStore):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LocaMask/1"
        def log_message(self, fmt, *args): pass  # stay quiet; no telemetry
        def _json(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers(); self.wfile.write(body)
        def do_GET(self):
            parsed = urlparse(self.path)
            try:
                if parsed.path == "/health":
                    self._json(200, {"status": "ok", "service": "locamask"})
                elif parsed.path == "/location":
                    self._json(200, location_payload(store.load()))
                elif parsed.path == "/presets":
                    self._json(200, {"presets": [p.to_dict() for p in profiles_mod.list_profiles()]})
                elif parsed.path == "/history":
                    limit = int(parse_qs(parsed.query).get("limit", ["20"])[0])
                    self._json(200, {"history": store.history(limit)})
                else:
                    self._json(404, {"error": "not found", "routes": ["/health", "/location", "/presets", "/history"]})
            except Exception as exc:  # keep server alive, report JSON error
                self._json(500, {"error": str(exc)})
    return Handler

def make_server(host="127.0.0.1", port=8765, store=None) -> ThreadingHTTPServer:
    if host not in ALLOWED_HOSTS:
        raise ValidationError(f"refusing to bind non-localhost host {host!r} (privacy: localhost only)")
    return ThreadingHTTPServer((host, int(port)), make_handler(store or StateStore()))

def serve(host="127.0.0.1", port=8765, store=None) -> None:
    server = make_server(host, port, store)
    actual_host, actual_port = server.server_address[:2]
    print(f"locamask: serving http://{actual_host}:{actual_port}/location (Ctrl-C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
