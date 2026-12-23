import argparse
from math import isfinite
import re

from dragonseek.checker import MAX_WORKERS, MIN_HOST_DELAY, check_all
from dragonseek.exporters import export
from dragonseek.sites import load_sites


USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,40}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dragonseek",
        description="DragonSeek - search for a public username across configured sites.",
    )
    parser.add_argument("username", nargs="?", help="username to search for")
    parser.add_argument(
        "-f",
        "--format",
        choices=("txt", "csv", "json", "html", "md"),
        default="txt",
        help="report format (default: txt)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="results",
        help="directory for the generated report (default: results)",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=float,
        default=8,
        help="network timeout in seconds (default: 8)",
    )
    parser.add_argument(
        "-w",
        "--workers",
        type=int,
        default=MAX_WORKERS,
        help=f"concurrent checks (maximum: {MAX_WORKERS}; default: {MAX_WORKERS})",
    )
    parser.add_argument(
        "--host-delay",
        type=float,
        default=MIN_HOST_DELAY,
        help=f"minimum seconds between requests to the same site (default: {MIN_HOST_DELAY})",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not isfinite(args.timeout) or args.timeout <= 0:
        parser.error("timeout must be a finite number greater than zero")
    if args.workers <= 0:
        parser.error("workers must be greater than zero")
    if args.workers > MAX_WORKERS:
        parser.error(f"workers cannot exceed {MAX_WORKERS}")
    if not isfinite(args.host_delay) or args.host_delay < MIN_HOST_DELAY:
        parser.error(f"host delay must be finite and at least {MIN_HOST_DELAY} second")

    username = args.username or input("Username: ").strip()

    if not USERNAME_PATTERN.fullmatch(username):
        parser.error("username must contain 1-40 letters, digits, dots, underscores, or hyphens")

    try:
        sites = load_sites()
        results = check_all(
            sites,
            username,
            timeout=args.timeout,
            workers=args.workers,
            host_delay=args.host_delay,
        )
    except (FileNotFoundError, OSError, ValueError) as exc:
        parser.error(str(exc))

    print(f"\nDragonSeek | @{username}\n")
    for item in results:
        print(f"[{item['status']:<10}] {item['site']}")

    try:
        report = export(results, username, args.format, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    possible_profiles = sum(item["status"] == "POSSIBLE" for item in results)

    print(f"\nPossible profiles: {possible_profiles}")
    print(f"Report: {report}")


if __name__ == "__main__":
    main()
