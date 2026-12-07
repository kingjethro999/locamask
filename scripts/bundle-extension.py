#!/usr/bin/env python3
"""Bundle the LocaMask extension for Chrome and Firefox, concurrently.

Usage:
    scripts/bundle-extension.py [chrome|firefox|all] [--outdir DIR]

Default (all) builds both zips in parallel into dist-extension/:
    locamask-chrome.zip    manifest.json as-is (MV3 service worker)
    locamask-firefox.zip   manifest.firefox.json written as manifest.json
                           (background.scripts — Firefox has no service
                           workers for extensions)
All other files are identical; manifest.firefox.json itself is excluded
from both zips (in the Firefox zip its content *is* manifest.json).
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXTENSION = ROOT / "extension"
MANIFEST_SOURCES = {"chrome": EXTENSION / "manifest.json", "firefox": EXTENSION / "manifest.firefox.json"}


def build_one(target: str, outdir: Path) -> Path:
    manifest = json.loads(MANIFEST_SOURCES[target].read_text(encoding="utf-8"))
    outdir.mkdir(parents=True, exist_ok=True)
    out = outdir / f"locamask-{target}.zip"
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(p for p in EXTENSION.rglob("*") if p.is_file()):
            if f.name in ("manifest.json", "manifest.firefox.json"):
                continue
            zf.write(f, f.relative_to(EXTENSION).as_posix())
        zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Bundle LocaMask extension zips (Chrome + Firefox, concurrently)")
    ap.add_argument("target", nargs="?", default="all", choices=["chrome", "firefox", "all"])
    ap.add_argument("--outdir", default=str(ROOT / "dist-extension"), help="output directory (default: dist-extension/)")
    args = ap.parse_args(argv)
    outdir = Path(args.outdir).expanduser()
    targets = ["chrome", "firefox"] if args.target == "all" else [args.target]
    with ThreadPoolExecutor(max_workers=len(targets)) as pool:
        outputs = list(pool.map(lambda t: build_one(t, outdir), targets))
    for out in outputs:
        manifest = json.loads(zipfile.ZipFile(out).read("manifest.json"))
        print(f"{out} ({out.stat().st_size} bytes, v{manifest.get('version')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
