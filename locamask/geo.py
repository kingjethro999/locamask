"""Geography helpers: haversine distance, bearing, destination, random-nearby."""
from __future__ import annotations
import math, random
from .coords import validate_pair, validate_longitude, wrap_longitude
from .errors import ValidationError
EARTH_RADIUS_KM = 6371.0088

def haversine_km(lat1, lon1, lat2, lon2) -> float:
    lat1, lon1, lat2, lon2 = (math.radians(float(x)) for x in (lat1, lon1, lat2, lon2))
    dlat, dlon = lat2-lat1, lon2-lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return 2 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))

def initial_bearing_deg(lat1, lon1, lat2, lon2) -> float:
    y = math.sin(math.radians(float(lon2)-float(lon1))) * math.cos(math.radians(float(lat2)))
    x = math.cos(math.radians(float(lat1)))*math.sin(math.radians(float(lat2))) - math.sin(math.radians(float(lat1)))*math.cos(math.radians(float(lat2)))*math.cos(math.radians(float(lon2)-float(lon1)))
    return (math.degrees(math.atan2(y, x)) + 360.0) % 360.0

def destination_point(latitude, longitude, bearing_deg, distance_km) -> tuple[float, float]:
    """Point reached travelling distance_km from (lat,lon) at bearing."""
    lat, lon = validate_pair(latitude, longitude)
    if float(distance_km) < 0:
        raise ValidationError("distance must be >= 0")
    d = float(distance_km) / EARTH_RADIUS_KM
    t = math.radians(float(bearing_deg))
    p1, l1 = math.radians(lat), math.radians(lon)
    sin_p2 = math.sin(p1)*math.cos(d) + math.cos(p1)*math.sin(d)*math.cos(t)
    p2 = math.asin(max(-1.0, min(1.0, sin_p2)))
    l2 = l1 + math.atan2(math.sin(t)*math.sin(d)*math.cos(p1), math.cos(d)-math.sin(p1)*math.sin(p2))
    return round(math.degrees(p2), 5), round(wrap_longitude(math.degrees(l2)), 5)

def random_within_radius(latitude, longitude, radius_km, rng=None, seed=None) -> tuple[float, float]:
    """Uniformly random point within radius_km (the 'near horizons' picker)."""
    lat, lon = validate_pair(latitude, longitude)
    radius = float(radius_km)
    if not math.isfinite(radius) or radius <= 0:
        raise ValidationError("radius must be a positive number of kilometres")
    rand = rng if rng is not None else random.Random(seed)
    picked = destination_point(lat, lon, rand.uniform(0, 360), radius * math.sqrt(rand.random()))
    # destination_point rounds; re-validate the result stays in range
    return validate_pair(picked[0], validate_longitude(picked[1]))
