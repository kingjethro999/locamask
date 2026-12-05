"""LocaMask CLI. Run `locamask --help` for commands; see README/docs/usage.md."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import __version__
from .coords import format_coordinates, parse_pair, validate_pair
from .errors import LocaMaskError
from .geo import haversine_km, random_within_radius
from .models import Profile
from .state import StateStore
from . import profiles as profiles_mod

def _store() -> StateStore:
    return StateStore()

def _print_state(state, prefix: str = "") -> None:
    status = "ON (masking)" if state.enabled else "OFF (not masking)"
    where = format_coordinates(state.latitude, state.longitude) if state.latitude is not None else "not set"
    print(f"{prefix}status: {status}")
    print(f"{prefix}profile: {state.profile_name or '-'}")
    print(f"{prefix}location: {where}")
    print(f"{prefix}accuracy: {state.accuracy_m} m")
    if state.updated_at: print(f"{prefix}updated: {state.updated_at}")

def _print_profile(p: Profile) -> None:
    kind = "built-in" if p.builtin else "user"
    note = f"  # {p.note}" if p.note else ""
    print(f"{p.name:20s} {format_coordinates(p.latitude, p.longitude)}  ({kind}){note}")

def cmd_status(args) -> int:
    _print_state(_store().load()); return 0

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="locamask", description="Locally mask/toggle your location for maps, websites and local apps. Educational tool — masks reported location, not IP geolocation (use a VPN).")
    parser.add_argument("--version", action="version", version=f"locamask {__version__}")
    sub = parser.add_subparsers(dest="command")
    p = sub.add_parser("status", help="show current masked location / on-off state"); p.set_defaults(func=cmd_status)
    # PARSER-INSERT
    p = sub.add_parser("set", help="set masked coordinates and turn mask ON"); p.add_argument("coordinates", nargs="+", help="LAT LON or LAT,LON")
    p.add_argument("--label", default=None, help="profile label (default: custom)"); p.add_argument("--accuracy", type=float, default=25.0, help="accuracy in metres (default 25)")
    p.set_defaults(func=cmd_set)
    return parser

def main(argv=None) -> int:
    parser = build_parser(); args = parser.parse_args(argv)
    func = getattr(args, "func", None)
    if func is None:
        parser.print_help(); return 0
    try:
        return int(func(args) or 0)
    except LocaMaskError as exc:
        print(f"Error: {exc}", file=sys.stderr); return 2
    except BrokenPipeError:
        return 0


def cmd_set(args) -> int:
    coords = list(args.coordinates)
    if len(coords) == 1:
        lat, lon = parse_pair(coords[0])
    elif len(coords) == 2:
        lat, lon = validate_pair(coords[0], coords[1])
    else:
        raise LocaMaskError("usage: locamask set LAT LON   (or  locamask set LAT,LON)")
    state = _store().activate_coordinates(lat, lon, label=args.label or "custom", accuracy_m=args.accuracy)
    print(f"Mask ON at {format_coordinates(lat, lon)} (profile: {state.profile_name})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
