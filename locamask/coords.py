"""Coordinate parsing/validation. Latitude [-90,90], longitude [-180,180]."""
from __future__ import annotations
import math
from .errors import ValidationError

def _to_float(value, label: str) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number, got {value!r}") from None
    if not math.isfinite(out):
        raise ValidationError(f"{label} must be finite, got {value!r}")
    return out

def validate_latitude(value) -> float:
    lat = _to_float(value, "latitude")
    if not -90.0 <= lat <= 90.0:
        raise ValidationError(f"latitude out of range [-90, 90]: {lat}")
    return lat

def validate_longitude(value) -> float:
    lon = _to_float(value, "longitude")
    if not -180.0 <= lon <= 180.0:
        raise ValidationError(f"longitude out of range [-180, 180]: {lon}")
    return lon

def validate_pair(latitude, longitude) -> tuple[float, float]:
    return validate_latitude(latitude), validate_longitude(longitude)

def parse_pair(text: str) -> tuple[float, float]:
    """Parse 'LAT,LON' (comma or whitespace separated)."""
    parts = str(text).replace(",", " ").split()
    if len(parts) != 2:
        raise ValidationError(f"expected two coordinates 'LAT,LON', got {text!r}")
    return validate_pair(parts[0], parts[1])

def wrap_longitude(lon: float) -> float:
    """Wrap any longitude into (-180, 180]."""
    return (float(lon) + 180.0) % 360.0 - 180.0

def format_coordinates(latitude: float, longitude: float) -> str:
    return f"{latitude:.5f}°, {longitude:.5f}°"


def parse_coordinate_args(parts) -> tuple[float, float]:
    """Parse CLI coordinate tokens: ['6.41,', '5.62'], ['6.41,5.62'], or ['6.41', '5.62'].

    Joining first makes the natural shell form `set LAT, LON` (comma attached
    to latitude, longitude as the next argv token) work instead of failing
    with "latitude must be a number, got '6.41,'".
    """
    tokens = " ".join(str(p) for p in parts).replace(",", " ").split()
    if len(tokens) != 2:
        raise ValidationError("expected two coordinates: LAT LON or LAT,LON")
    return validate_pair(tokens[0], tokens[1])
