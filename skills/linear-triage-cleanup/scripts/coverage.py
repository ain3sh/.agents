"""Split a private Linear snapshot or reconcile one finding per eligible ID."""

import argparse
import json
from pathlib import Path


def ids(path: Path) -> set[str]:
    result = set()
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if len(line.split()) != 1 or line != line.strip():
            raise SystemExit(f"{path}:{number}: expected one ID")
        if line in result:
            raise SystemExit(f"{path}:{number}: repeated ID {line}")
        result.add(line)
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matches", type=Path)
    parser.add_argument("excluded", type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--workers", type=int)
    mode.add_argument("--check", metavar="REVIEWED", type=Path)
    args = parser.parse_args()

    matches, excluded = ids(args.matches), ids(args.excluded)
    if excluded - matches:
        parser.error(f"excluded IDs outside snapshot: {sorted(excluded - matches)}")
    eligible = matches - excluded

    if args.check:
        reviewed = ids(args.check)
        if reviewed != eligible:
            parser.error(
                f"missing: {sorted(eligible - reviewed)}; "
                f"unexpected: {sorted(reviewed - eligible)}"
            )
        print(f"{len(reviewed)} eligible IDs accounted for once")
        return

    if args.workers < 1:
        parser.error("worker count must be positive")
    ordered = sorted(eligible)
    for index in range(min(args.workers, len(ordered))):
        print(json.dumps(ordered[index :: args.workers]))


if __name__ == "__main__":
    main()
