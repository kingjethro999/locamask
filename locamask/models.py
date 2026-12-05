"""Data models: Profile (named location), LocationState, HistoryEntry."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
from .coords import validate_pair
from .errors import ValidationError

def _accuracy(value) -> float:
    try: acc = float(value)
    except (TypeError, ValueError): raise ValidationError(f"accuracy must be a number, got {value!r}") from None
    if acc < 0: raise ValidationError("accuracy must be >= 0")
    return acc

@dataclass(frozen=True)
class Profile:
    name: str
    latitude: float
    longitude: float
    note: str = ""
    builtin: bool = False
    def __post_init__(self):
        if not str(self.name).strip(): raise ValidationError("profile name must not be empty")
        lat, lon = validate_pair(self.latitude, self.longitude)
        object.__setattr__(self, "name", str(self.name).strip())
        object.__setattr__(self, "latitude", lat); object.__setattr__(self, "longitude", lon)
    def to_dict(self) -> dict:
        return {"name": self.name, "latitude": self.latitude, "longitude": self.longitude, "note": self.note, "builtin": self.builtin}
    @classmethod
    def from_dict(cls, data: dict) -> "Profile":
        if not isinstance(data, dict): raise ValidationError(f"profile must be an object, got {type(data).__name__}")
        return cls(name=data.get("name",""), latitude=data.get("latitude"), longitude=data.get("longitude"), note=str(data.get("note","")), builtin=bool(data.get("builtin", False)))

@dataclass
class LocationState:
    enabled: bool = False
    profile_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    accuracy_m: float = 25.0
    updated_at: Optional[str] = None
    def validate(self) -> "LocationState":
        if (self.latitude is None) != (self.longitude is None):
            raise ValidationError("state must have both latitude and longitude, or neither")
        if self.latitude is not None: self.latitude, self.longitude = validate_pair(self.latitude, self.longitude)
        self.accuracy_m = _accuracy(self.accuracy_m); return self
    def to_dict(self) -> dict:
        return {"enabled": self.enabled, "profile_name": self.profile_name, "latitude": self.latitude, "longitude": self.longitude, "accuracy_m": self.accuracy_m, "updated_at": self.updated_at}
    @classmethod
    def from_dict(cls, data: dict) -> "LocationState":
        if not isinstance(data, dict): raise ValidationError("state must be a JSON object")
        return cls(enabled=bool(data.get("enabled", False)), profile_name=data.get("profile_name"), latitude=data.get("latitude"), longitude=data.get("longitude"), accuracy_m=_accuracy(data.get("accuracy_m", 25.0)), updated_at=data.get("updated_at")).validate()

@dataclass(frozen=True)
class HistoryEntry:
    timestamp: str
    action: str
    profile_name: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    message: str = ""
    def to_dict(self) -> dict:
        return {"timestamp": self.timestamp, "action": self.action, "profile_name": self.profile_name, "latitude": self.latitude, "longitude": self.longitude, "message": self.message}
