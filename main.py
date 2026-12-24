import argparse
import os
import re
import sys
from math import isfinite

from dragonseek.checker import MAX_WORKERS, MIN_HOST_DELAY, check_all
from dragonseek.exporters import export
from dragonseek.sites import load_sites


USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,40}")
RESET = "\033[0m"
COLORS = {
    "green": "\033[92m",
    "cyan": "\033[96m",
    "gray": "\033[90m",
    "yellow": "\033[93m",
}


def colorize(value: str, color: str, enabled: bool) -> str:
    if not enabled:
        return value
    return f"{COLORS[color]}{value}{RESET}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dragonseek",
        description="Search for a public username across configured sites.",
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
    parser.add_argument(
        "--color",
        choices=("auto", "always", "never"),
        default="auto",
        help="terminal color mode (default: auto)",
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

    use_color = args.color == "always" or (
        args.color == "auto"
        and sys.stdout.isatty()
        and "NO_COLOR" not in os.environ
    )
    prompt = colorize("Username: ", "cyan", use_color)
    username = args.username or input(prompt).strip()

    if not USERNAME_PATTERN.fullmatch(username):
        parser.error("username must contain 1-40 letters, digits, dots, underscores, or hyphens")

    heading = colorize("DRAGONSEEK // PUBLIC PROFILE CHECK", "green", use_color)
    print(f"\n{heading} | {colorize('@' + username, 'cyan', use_color)}\n", flush=True)
    try:
        sites = load_sites()
        print(f"Checking {len(sites)} sites...\n", flush=True)
        status_colors = {
            "POSSIBLE": "green",
            "NOT_FOUND": "gray",
            "UNKNOWN": "yellow",
        }

        def show_result(item: dict[str, str]) -> None:
            status = item["status"]
            label = colorize(f"[{status:<10}]", status_colors[status], use_color)
            print(f"{label} {item['site']}", flush=True)

        results = check_all(
            sites,
            username,
            timeout=args.timeout,
            workers=args.workers,
            host_delay=args.host_delay,
            on_result=show_result,
        )
    except (FileNotFoundError, OSError, ValueError) as exc:
        parser.error(str(exc))

    try:
        report = export(results, username, args.format, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    possible_profiles = sum(item["status"] == "POSSIBLE" for item in results)

    summary = colorize(f"Possible profiles: {possible_profiles}", "cyan", use_color)
    print(f"\n{summary}")
    print(f"{colorize('Report:', 'cyan', use_color)} {report}")


if __name__ == "__main__":
    main()
