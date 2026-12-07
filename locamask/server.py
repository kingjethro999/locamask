"""Localhost-only JSON server for local apps: GET /health /location /presets /history."""
from __future__ import annotations
import html, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from .coords import validate_pair
from .errors import ValidationError
from . import profiles as profiles_mod
from .state import StateStore

ALLOWED_HOSTS = {"127.0.0.1", "localhost"}

# Static demo page (repo demo/ folder); falls back to demo_html() when the
# package is installed without the repo checkout.
DEMO_ASSETS = {
    "/demo": ("index.html", "text/html; charset=utf-8"),
    "/demo/index.html": ("index.html", "text/html; charset=utf-8"),
    "/demo/demo.js": ("demo.js", "text/javascript; charset=utf-8"),
    "/demo/demo.css": ("demo.css", "text/css; charset=utf-8"),
}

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

def demo_html(state) -> str:
    profile = html.escape(state.profile_name or "-")
    lat = state.latitude if state.latitude is not None else "null"
    lon = state.longitude if state.longitude is not None else "null"
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<title>LocaMask</title></head><body>"
            "<h1>LocaMask</h1>"
            f"<p>Mask: <strong>{'ON' if state.enabled else 'OFF'}</strong> · profile: {profile}</p>"
            f"<p>Reported location: {lat}, {lon}</p>"
            "<p><a href=\"/location\">/location</a> · <a href=\"/presets\">/presets</a> · "
            "<a href=\"/health\">/health</a></p>"
            "<p>Load the browser extension and reload a maps tab to see the masked fix in websites.</p>"
            "</body></html>")

def make_handler(store: StateStore):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LocaMask/1"
        def log_message(self, fmt, *args): pass  # stay quiet; no telemetry
        def _cors(self):
            # Lets the browser extension (and local web apps) read CLI state.
            # Read-only GET API on loopback; payload is the *masked* location.
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Vary", "Origin")
        def do_OPTIONS(self):
            self.send_response(204)
            self._cors()
            self.send_header("Content-Length", "0")
            self.end_headers()
        def _json(self, code, payload):
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self._cors()
            self.end_headers(); self.wfile.write(body)
        def _bytes(self, code, body, content_type):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers(); self.wfile.write(body)
        def _html(self, code, text):
            self._bytes(code, text.encode(), "text/html; charset=utf-8")
        def do_POST(self):
            parsed = urlparse(self.path)
            if parsed.path != "/location":
                self._json(404, {"error": "not found", "routes": ["GET /location", "POST /location"]}); return
            try:
                length = int(self.headers.get("Content-Length") or 0)
                if length <= 0 or length > 4096: raise ValidationError("request body must be 1..4096 bytes of JSON")
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                lat, lon = validate_pair(payload.get("latitude"), payload.get("longitude"))
                accuracy = float(payload.get("accuracy_m", 25))
                if accuracy < 0: raise ValidationError("accuracy_m must be >= 0")
                label = str(payload.get("profile_name") or "custom").strip()[:64] or "custom"
                if payload.get("enabled"):
                    state = store.activate_coordinates(lat, lon, label=label, accuracy_m=accuracy)
                else:
                    state = store.load()
                    state.enabled = False; state.profile_name = label
                    state.latitude = lat; state.longitude = lon; state.accuracy_m = accuracy
                    store.save(state)
                    store.record("deactivate", label, lat, lon, "toggled off via extension")
                self._json(200, location_payload(state))
            except Exception as exc:
                self._json(400, {"error": str(exc)})
        def do_GET(self):
            parsed = urlparse(self.path)
            try:
                if parsed.path == "/":
                    self._html(200, demo_html(store.load()))
                elif parsed.path in DEMO_ASSETS:
                    filename, ctype = DEMO_ASSETS[parsed.path]
                    asset = Path(__file__).resolve().parent.parent / "demo" / filename
                    if asset.is_file():
                        self._bytes(200, asset.read_bytes(), ctype)
                    elif filename == "index.html":
                        self._html(200, demo_html(store.load()))
                    else:
                        self._json(404, {"error": "demo asset not available in this install"})
                elif parsed.path == "/health":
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
