"""Mask on/off state + history. Coordinates are kept (but inert) when toggled off."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from .errors import LocaMaskError, ValidationError
from .models import HistoryEntry, LocationState, Profile
from .coords import validate_pair
from . import paths, storage

def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

class StateStore:
    def __init__(self, state_file=None, history_file=None):
        self.state_file = Path(state_file) if state_file else paths.state_path()
        self.history_file = Path(history_file) if history_file else paths.history_path()

    def load(self) -> LocationState:
        raw = storage.read_json(self.state_file, default=None)
        return LocationState.from_dict(raw) if raw is not None else LocationState()

    def save(self, state: LocationState) -> LocationState:
        state.validate(); state.updated_at = _now()
        storage.write_json(self.state_file, state.to_dict())
        return state

    def record(self, action, profile_name=None, latitude=None, longitude=None, message="") -> HistoryEntry:
        entries = storage.read_json(self.history_file, default=[])
        if not isinstance(entries, list): entries = []
        entry = HistoryEntry(_now(), action, profile_name, latitude, longitude, message)
        entries.append(entry.to_dict())
        storage.write_json(self.history_file, entries[-500:])  # cap history at 500
        return entry

    def history(self, limit: int = 20) -> list[dict]:
        entries = storage.read_json(self.history_file, default=[])
        return list(reversed(entries))[: max(0, int(limit))] if isinstance(entries, list) else []
