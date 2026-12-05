"""Detect a Chromium-family browser and launch it with the LocaMask extension."""
from __future__ import annotations
import shutil, subprocess
from pathlib import Path
from .errors import LocaMaskError, ValidationError

# name -> candidate executable names, in preference order
BROWSERS = {
    "google-chrome": ["google-chrome", "google-chrome-stable", "chrome"],
    "chromium": ["chromium", "chromium-browser"],
    "microsoft-edge": ["microsoft-edge", "msedge"],
    "brave": ["brave-browser", "brave"],
    "firefox": ["firefox"],
}

def extension_dir() -> Path:
    """Repo checkout layout: <root>/extension next to the locamask package."""
    return Path(__file__).resolve().parent.parent / "extension"

def detect_browsers() -> dict[str, str]:
    found = {}
    for name, candidates in BROWSERS.items():
        for cand in candidates:
            path = shutil.which(cand)
            if path: found[name] = path; break
    return found

def build_launch_command(browser_name: str, executable: str, url: str, ext_dir=None) -> list[str]:
    ext = str(Path(ext_dir) if ext_dir else extension_dir())
    if browser_name == "firefox":
        return [executable, url]  # Firefox cannot --load-extension; see README
    return [executable, f"--load-extension={ext}", "--no-first-run", url]
