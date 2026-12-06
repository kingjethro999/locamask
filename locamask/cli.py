"""LocaMask CLI. Run `locamask --help` for commands; see README/docs/usage.md."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
from . import __version__
from .coords import format_coordinates, parse_coordinate_args, parse_pair, validate_pair
from .errors import LocaMaskError, ValidationError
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
    state = _store().load()
    if getattr(args, "json", False):
        print(json.dumps(state.to_dict(), indent=2))
    else:
        _print_state(state)
    return 0

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="locamask", description="Locally mask/toggle your location for maps, websites and local apps. Educational tool — masks reported location, not IP geolocation (use a VPN).")
    parser.add_argument("--version", action="version", version=f"locamask {__version__}")
    sub = parser.add_subparsers(dest="command")
    p = sub.add_parser("status", help="show current masked location / on-off state"); p.add_argument("--json", action="store_true", help="machine-readable JSON"); p.set_defaults(func=cmd_status)
    # PARSER-INSERT
    p = sub.add_parser("set", help="set masked coordinates and turn mask ON"); p.add_argument("coordinates", nargs="+", help="LAT LON or LAT,LON")
    p.add_argument("--label", default=None, help="profile label (default: custom)"); p.add_argument("--accuracy", type=float, default=25.0, help="accuracy in metres (default 25)")
    p.set_defaults(func=cmd_set)
    p = sub.add_parser("on", help="turn mask ON (optionally at a preset)"); p.add_argument("profile", nargs="?", help="preset name, e.g. school-gate"); p.add_argument("--accuracy", type=float, default=25.0); p.set_defaults(func=cmd_on)
    p = sub.add_parser("off", help="turn mask OFF (keeps last coordinates, inert)"); p.set_defaults(func=cmd_off)
    p = sub.add_parser("toggle", help="toggle mask ON/OFF"); p.set_defaults(func=cmd_toggle)
    p = sub.add_parser("preset", help="manage location presets"); pp = p.add_subparsers(dest="preset_command")
    sp = pp.add_parser("list", help="list built-in and user presets"); sp.add_argument("--json", action="store_true", help="machine-readable JSON"); sp.set_defaults(func=cmd_preset_list)
    sp = pp.add_parser("show", help="show one preset"); sp.add_argument("name"); sp.set_defaults(func=cmd_preset_show)
    sp = pp.add_parser("use", help="turn mask ON at a preset"); sp.add_argument("name"); sp.add_argument("--accuracy", type=float, default=25.0); sp.set_defaults(func=cmd_preset_use)
    sp = pp.add_parser("add", help="save your own preset"); sp.add_argument("name"); sp.add_argument("coordinates", nargs="+", help="LAT LON or LAT,LON"); sp.add_argument("--note", default=""); sp.set_defaults(func=cmd_preset_add)
    sp = pp.add_parser("remove", help="remove a user preset (not built-ins)"); sp.add_argument("name"); sp.set_defaults(func=cmd_preset_remove)
    p = sub.add_parser("random", help="pick a random point within N km ('near horizons')"); p.add_argument("--near", help="LAT,LON centre (default: current location)"); p.add_argument("--within-km", type=float, default=5.0); p.add_argument("--seed", type=int, default=None); p.add_argument("--activate", action="store_true", help="also turn mask ON there"); p.set_defaults(func=cmd_random)
    p = sub.add_parser("nearby", help="list presets nearest to LAT,LON by distance"); p.add_argument("coordinates", nargs="+"); p.add_argument("--limit", type=int, default=5); p.set_defaults(func=cmd_nearby)
    p = sub.add_parser("history", help="show recent mask changes"); p.add_argument("--limit", type=int, default=20); p.add_argument("--clear", action="store_true", help="clear history instead of printing it"); p.add_argument("--json", action="store_true", help="machine-readable JSON"); p.set_defaults(func=cmd_history)
    p = sub.add_parser("export", help="export user presets + state as JSON (stdout or --output)"); p.add_argument("--output", "-o", default=None); p.set_defaults(func=cmd_export)
    p = sub.add_parser("import", help="import JSON from `locamask export` (file or - for stdin)"); p.add_argument("file"); p.set_defaults(func=cmd_import)
    p = sub.add_parser("init", help="create config/state directories"); p.set_defaults(func=cmd_init)
    p = sub.add_parser("reset", help="clear mask state and history"); p.set_defaults(func=cmd_reset)
    p = sub.add_parser("doctor", help="diagnose environment (python, config, extension, browser)"); p.add_argument("--json", action="store_true", help="machine-readable JSON"); p.set_defaults(func=cmd_doctor)
    p = sub.add_parser("serve", help="serve current location as JSON on localhost"); p.add_argument("--host", default="127.0.0.1"); p.add_argument("--port", type=int, default=8765); p.add_argument("--open", action="store_true", help="open the demo page in your browser"); p.set_defaults(func=cmd_serve)
    p = sub.add_parser("browser", help="launch a browser with the extension loaded"); p.add_argument("--browser", default=None, help="google-chrome|chromium|microsoft-edge|brave|firefox"); p.add_argument("--url", default="https://maps.google.com"); p.add_argument("--serve", action="store_true", help="also serve CLI state on 127.0.0.1:8765 so the extension syncs (blocks; Ctrl-C to stop)"); p.add_argument("targets", nargs="*", metavar="[BROWSER|serve]", help="shorthand tokens, e.g. `locamask browser firefox serve`"); p.set_defaults(func=cmd_browser)
    p = sub.add_parser("extension-path", help="print path to the browser extension folder"); p.set_defaults(func=cmd_extension_path)
    p = sub.add_parser("completion", help="print shell completion script"); p.add_argument("shell", choices=["bash", "zsh", "powershell"]); p.set_defaults(func=cmd_completion)
    sp = pp.add_parser("search", help="search presets by name or note"); sp.add_argument("query"); sp.add_argument("--json", action="store_true"); sp.set_defaults(func=cmd_preset_search)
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
    lat, lon = parse_coordinate_args(args.coordinates)
    state = _store().activate_coordinates(lat, lon, label=args.label or "custom", accuracy_m=args.accuracy)
    print(f"Mask ON at {format_coordinates(lat, lon)} (profile: {state.profile_name})")
    return 0


def cmd_on(args) -> int:
    store = _store()
    if getattr(args, "profile", None):
        store.activate(profiles_mod.get_profile(args.profile), accuracy_m=args.accuracy)
        store.toggle()
    _print_state(store.load()); return 0

def cmd_off(args) -> int:
    _print_state(_store().deactivate()); return 0

def cmd_toggle(args) -> int:
    _print_state(_store().toggle()); return 0


def cmd_preset_list(args) -> int:
    if getattr(args, "json", False):
        print(json.dumps({"presets": [p.to_dict() for p in profiles_mod.list_profiles()]}, indent=2))
        return 0
    for prof in profiles_mod.list_profiles(): _print_profile(prof)
    return 0

def cmd_preset_show(args) -> int:
    _print_profile(profiles_mod.get_profile(args.name)); return 0


def cmd_preset_use(args) -> int:
    prof = profiles_mod.get_profile(args.name)
    _store().activate(prof, accuracy_m=args.accuracy)
    print(f"Mask ON at preset {prof.name}: {format_coordinates(prof.latitude, prof.longitude)}")




def cmd_preset_add(args) -> int:
    lat, lon = parse_coordinate_args(args.coordinates)
    prof = profiles_mod.save_user_profile(Profile(args.name, lat, lon, note=args.note or ""))
    print(f"Saved preset {prof.name}: {format_coordinates(lat, lon)}"); return 0


def cmd_preset_remove(args) -> int:
    removed = profiles_mod.remove_user_profile(args.name)
    print(f"Removed preset {removed.name}"); return 0


def _coords_from_args(args) -> tuple[float, float]:
    return parse_coordinate_args(args.coordinates)

def cmd_random(args) -> int:
    store = _store()
    if args.near:
        lat0, lon0 = parse_pair(args.near)
    else:
        st = store.load()
        if st.latitude is None: raise LocaMaskError("no current location: pass --near LAT,LON or run `locamask set ...` first")
        lat0, lon0 = st.latitude, st.longitude
    lat, lon = random_within_radius(lat0, lon0, args.within_km, seed=args.seed)
    dist = haversine_km(lat0, lon0, lat, lon)
    print(f"Random point {dist:.2f} km from {format_coordinates(lat0, lon0)}: {format_coordinates(lat, lon)}")
    if args.activate:
        store.activate_coordinates(lat, lon, label=f"random-{args.within_km:g}km")
        print("Mask ON at that point. Run `locamask status` to confirm.")
    return 0


def cmd_nearby(args) -> int:
    lat, lon = _coords_from_args(args)
    ranked = sorted(profiles_mod.list_profiles(), key=lambda p: haversine_km(lat, lon, p.latitude, p.longitude))
    for prof in ranked[: args.limit]:
        d = haversine_km(lat, lon, prof.latitude, prof.longitude)
        print(f"{d:9.2f} km  {prof.name:20s} {format_coordinates(prof.latitude, prof.longitude)}")
    return 0


def cmd_history(args) -> int:
    if getattr(args, "clear", False):
        _store().clear_history(); print("History cleared."); return 0
    entries = _store().history(args.limit)
    if getattr(args, "json", False):
        print(json.dumps({"history": entries}, indent=2)); return 0
    if not entries: print("No history yet. Use `locamask set ...` or `locamask preset use ...` first."); return 0
    for e in entries:
        where = format_coordinates(e["latitude"], e["longitude"]) if e.get("latitude") is not None else "-"
        print(f"{e.get('timestamp','?')}  {e.get('action','?'):10s} {e.get('profile_name') or '-':18s} {where}  {e.get('message','')}")
    return 0


def cmd_export(args) -> int:
    from .storage import write_json as _write_json
    store = _store()
    user = profiles_mod.load_user_profiles()
    payload = {"format": "locamask-export", "version": __version__,
               "profiles": [p.to_dict() for p in user.values()], "state": store.load().to_dict()}
    if args.output:
        _write_json(Path(args.output), payload); print(f"Exported to {args.output} ({len(user)} user profile(s))")
    else:
        print(json.dumps(payload, indent=2))
    return 0


def cmd_import(args) -> int:
    from .models import LocationState
    raw_text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
    try: payload = json.loads(raw_text)
    except json.JSONDecodeError as exc: raise LocaMaskError(f"import file is not valid JSON: {exc}") from exc
    if not isinstance(payload, dict): raise LocaMaskError("import file must be a JSON object from `locamask export`")
    store = _store(); saved = 0
    for item in payload.get("profiles", []):
        prof = Profile.from_dict(item)
        if prof.builtin: continue  # built-ins are not user data
        profiles_mod.save_user_profile(prof); saved += 1
    if isinstance(payload.get("state"), dict):
        store.save(LocationState.from_dict(payload["state"])); store.record("import", message=f"{saved} profile(s) imported")
    print(f"Imported {saved} user profile(s)."); return 0


def cmd_init(args) -> int:
    from . import paths
    from .storage import write_json as _write_json
    paths.ensure_dirs()
    if not paths.profiles_path().is_file():
        _write_json(paths.profiles_path(), {})
    print(f"config:  {paths.config_dir()}")
    print(f"state:   {paths.state_dir()}")
    print("Next: `locamask preset use school-gate` or `locamask set LAT LON`, then load the extension (see README).")
    return 0

def cmd_reset(args) -> int:
    _store().reset(); print("LocaMask state and history cleared."); return 0


def cmd_doctor(args) -> int:
    from .doctor import format_report, run_checks
    checks = run_checks(_store())
    if getattr(args, "json", False):
        print(json.dumps({"checks": checks}, indent=2))
    else:
        print(format_report(checks))
    return 1 if any(c["status"] == "fail" for c in checks) else 0


def cmd_serve(args) -> int:
    from .server import serve
    if getattr(args, "open", False):
        import webbrowser
        webbrowser.open(f"http://{args.host}:{args.port}/demo")
    serve(host=args.host, port=args.port, store=_store()); return 0


def cmd_browser(args) -> int:
    from .browser import launch
    aliases = {"firefox": "firefox", "chrome": "google-chrome", "google-chrome": "google-chrome",
               "chromium": "chromium", "edge": "microsoft-edge", "microsoft-edge": "microsoft-edge", "brave": "brave"}
    browser_name = args.browser; serve_flag = bool(getattr(args, "serve", False))
    for tok in getattr(args, "targets", []) or []:
        low = str(tok).lower()
        if low == "serve":
            serve_flag = True
        elif low in aliases:
            if browser_name and browser_name != aliases[low]:
                raise ValidationError(f"conflicting browsers: --browser {browser_name} vs {tok!r}")
            browser_name = aliases[low]
        else:
            raise ValidationError(f"unknown browser argument {tok!r}; use a browser name ({', '.join(sorted(aliases))}) and/or 'serve' — e.g. `locamask browser firefox serve`")
    name, cmd = launch(url=args.url, browser_name=browser_name)
    print(f"Launched {name} with LocaMask extension: {' '.join(cmd)}")
    print("If the extension did not load, install it manually (README: Browser extension).")
    if serve_flag:
        from .server import serve
        print("Serving CLI state for extension sync at http://127.0.0.1:8765/location (Ctrl-C to stop)")
        serve()
    return 0

def cmd_extension_path(args) -> int:
    from .browser import extension_dir
    print(extension_dir()); return 0


def cmd_completion(args) -> int:
    from .completion import BASH_COMPLETION, POWERSHELL_COMPLETION, ZSH_COMPLETION
    scripts = {"bash": BASH_COMPLETION, "zsh": ZSH_COMPLETION, "powershell": POWERSHELL_COMPLETION}
    print(scripts[args.shell], end="")
    return 0


def cmd_preset_search(args) -> int:
    q = args.query.lower()
    hits = [p for p in profiles_mod.list_profiles() if q in p.name or q in p.note.lower()]
    if getattr(args, "json", False):
        print(json.dumps({"presets": [p.to_dict() for p in hits]}, indent=2)); return 0
    if not hits: print(f"No presets matching {args.query!r}.")
    for prof in hits: _print_profile(prof)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
