"""`python -m locamask` entry point (full CLI lands in locamask/cli.py)."""
from locamask import __version__
def main() -> int:
    print(f"locamask {__version__} — run `locamask --help` (see README)")
    return 0
if __name__ == "__main__":
    raise SystemExit(main())
