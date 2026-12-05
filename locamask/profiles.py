"""Location presets: built-ins (incl. the brief's example coordinates) + user profiles."""
from __future__ import annotations
import re
from pathlib import Path
from .errors import NotFoundError, ValidationError
from .models import Profile
from . import paths, storage

_NAME_RE = re.compile(r"^[a-z0-9][a-z0-9 _-]{0,63}$")

def normalize_name(name: str) -> str:
    n = str(name).strip().lower()
    if not _NAME_RE.match(n):
        raise ValidationError(f"invalid profile name {name!r} (use letters, digits, -, _, space; max 64 chars)")
    return n

# Built-in examples. school-gate / brothers-school are the coordinates given in
# the project brief; abuja/lagos are generic public city coordinates for demos.
BUILTIN_PROFILES = [
    Profile("school-gate", 8.84979, 7.87825, note="Example preset from the project brief (near school gate)", builtin=True),
    Profile("brothers-school", 8.95533, 7.70401, note="Example preset from the project brief (brother's school)", builtin=True),
    Profile("abuja", 9.07648, 7.39857, note="Generic demo preset: Abuja, Nigeria", builtin=True),
    Profile("lagos", 6.52438, 3.37921, note="Generic demo preset: Lagos, Nigeria", builtin=True),
]

def builtin_profiles() -> list[Profile]:
    return list(BUILTIN_PROFILES)

def _user_file(path=None) -> Path:
    return Path(path) if path else paths.profiles_path()

def load_user_profiles(path=None) -> dict[str, Profile]:
    raw = storage.read_json(_user_file(path), default={})
    if not isinstance(raw, dict):
        raise ValidationError("profiles file must contain a JSON object")
    out = {}
    for key, value in raw.items():
        prof = Profile.from_dict(value)
        out[normalize_name(prof.name)] = Profile(prof.name, prof.latitude, prof.longitude, prof.note, False)
    return out

def save_user_profile(profile: Profile, path=None) -> Profile:
    name = normalize_name(profile.name)
    user = load_user_profiles(path)
    user[name] = Profile(name, profile.latitude, profile.longitude, profile.note, False)
    storage.write_json(_user_file(path), {k: v.to_dict() for k, v in sorted(user.items())})
    return user[name]

def remove_user_profile(name: str, path=None) -> Profile:
    key = normalize_name(name)
    if any(p.name == key for p in BUILTIN_PROFILES):
        raise ValidationError(f"{key!r} is a built-in preset and cannot be removed")
    user = load_user_profiles(path)
    if key not in user:
        raise NotFoundError(f"no user profile named {key!r}")
    removed = user.pop(key)
    storage.write_json(_user_file(path), {k: v.to_dict() for k, v in sorted(user.items())})
    return removed

def list_profiles(path=None) -> list[Profile]:
    merged = {p.name: p for p in BUILTIN_PROFILES}
    merged.update(load_user_profiles(path))  # user profiles win on name clash
    return [merged[k] for k in sorted(merged)]

def get_profile(name: str, path=None) -> Profile:
    key = normalize_name(name)
    for prof in list_profiles(path):
        if prof.name == key: return prof
    raise NotFoundError(f"unknown profile {key!r} (try `locamask preset list`)")
