"""`locamask doctor`: environment diagnostics (no network, no telemetry)."""
from __future__ import annotations
import json, sys
from pathlib import Path
from . import browser as browser_mod
from . import paths
from .state import StateStore

def run_checks(store=None) -> list[dict]:
    store = store or StateStore()
    checks = []
    def add(name, status, detail): checks.append({"name": name, "status": status, "detail": detail})
    py = sys.version_info
    add("python", "ok" if py >= (3, 10) else "fail", f"{py.major}.{py.minor}.{py.micro} (>= 3.10 required)")
    try:
        paths.ensure_dirs()
        add("config_dir", "ok", str(paths.config_dir()))
    except OSError as exc:
        add("config_dir", "fail", str(exc))
    try:
        st = store.load()
        add("state", "ok", f"mask {'ON' if st.enabled else 'OFF'} profile={st.profile_name or '-'}")
    except Exception as exc:
        add("state", "fail", str(exc))
    ext = browser_mod.extension_dir(); manifest = ext/"manifest.json"
    try:
        json.loads(manifest.read_text(encoding="utf-8"))
        add("extension", "ok", str(ext))
    except Exception as exc:
        add("extension", "warn", f"extension not ready at {ext} ({exc})")
    found = browser_mod.detect_browsers()
    add("browser", "ok" if found else "warn", ", ".join(found) or "no supported browser on PATH (extension can still be installed manually)")
    return checks

def format_report(checks) -> str:
    marks = {"ok": "OK ", "warn": "WARN", "fail": "FAIL"}
    lines = [f"[{marks.get(c['status'],'?')}] {c['name']}: {c['detail']}" for c in checks]
    lines.append("Note: LocaMask masks browser/app-reported location only; IP-based geolocation still needs a VPN/proxy.")
    return "\n".join(lines)
