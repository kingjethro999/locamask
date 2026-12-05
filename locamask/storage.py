"""Atomic, private (0600) JSON storage for profiles/state/history."""
from __future__ import annotations
import copy, json, os, tempfile
from pathlib import Path
from .errors import StorageError

def read_json(path, default=None):
    p = Path(path)
    if not p.is_file(): return copy.deepcopy(default)
    try:
        with p.open(encoding="utf-8") as fh: return json.load(fh)
    except (OSError, json.JSONDecodeError) as exc:
        raise StorageError(f"could not read {p}: {exc}") from exc

def write_json(path, data) -> Path:
    p = Path(path)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=p.name+".", suffix=".tmp", dir=str(p.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(data, fh, indent=2, sort_keys=True); fh.write("\n")
            try: os.chmod(tmp, 0o600)
            except OSError: pass
            os.replace(tmp, p)
        except BaseException:
            try: os.unlink(tmp)
            except OSError: pass
            raise
        try: os.chmod(p, 0o600)
        except OSError: pass
    except OSError as exc:
        raise StorageError(f"could not write {p}: {exc}") from exc
    return p
