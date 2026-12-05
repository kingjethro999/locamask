"""Where LocaMask keeps user data. Env override: LOCAMASK_HOME (best for tests)."""
from __future__ import annotations
import os, sys
from pathlib import Path

def _home_override() -> Path | None:
    v = os.environ.get("LOCAMASK_HOME")
    return Path(v).expanduser() if v else None

def config_dir() -> Path:
    o = _home_override()
    if o: return o
    if sys.platform == "win32":
        base = os.environ.get("APPDATA")
        return (Path(base) if base else Path.home()) / "locamask"
    xdg = os.environ.get("XDG_CONFIG_HOME")
    return ((Path(xdg) if xdg else Path.home()/".config") / "locamask")

def state_dir() -> Path:
    o = _home_override()
    if o: return o
    if sys.platform == "win32": return config_dir()
    xdg = os.environ.get("XDG_STATE_HOME")
    return ((Path(xdg) if xdg else Path.home()/".local"/"state") / "locamask")

def profiles_path() -> Path: return config_dir() / "profiles.json"
def state_path() -> Path: return state_dir() / "state.json"
def history_path() -> Path: return state_dir() / "history.json"

def ensure_dirs() -> None:
    config_dir().mkdir(parents=True, exist_ok=True)
    state_dir().mkdir(parents=True, exist_ok=True)
