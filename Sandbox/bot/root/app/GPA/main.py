from __future__ import annotations
import argparse
from pathlib import Path
from core.app import GPAApp

def main() -> int:
    parser = argparse.ArgumentParser(description="GPA v4.0 autonomous fictional police simulator")
    parser.add_argument("--workspace", default=".", help="Repository/workspace root")
    parser.add_argument("--once", action="store_true", help="Run one cycle (default behavior)")
    parser.add_argument("--offline", action="store_true", help="Do not call an AI provider")
    args = parser.parse_args()
    app = GPAApp(Path(args.workspace).resolve(), offline=args.offline)
    result = app.run_cycle()
    print(result)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
