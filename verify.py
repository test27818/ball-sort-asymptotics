"""Run the reproducible checks. Python 3.11+ and the standard library suffice."""
from pathlib import Path
import argparse
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
SLOW = {"verify_replication.py", "verify_transfer.py", "replay_rectangles.py"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="include the longer transfer and rectangle replays")
    args = parser.parse_args()
    jobs = [ROOT / "finite" / name for name in ("verify.py", "exclude.py")]
    jobs += sorted((ROOT / "checks").glob("*.py"))
    if not args.full:
        jobs = [f for f in jobs if f.name not in SLOW]
    for script in jobs:
        print(f"\n[{script.relative_to(ROOT).as_posix()}]", flush=True)
        subprocess.run([sys.executable, "-B", "-X", "utf8", str(script)], cwd=script.parent, check=True)
    print(f"\n{len(jobs)} checks completed.")


if __name__ == "__main__":
    main()
