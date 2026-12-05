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
