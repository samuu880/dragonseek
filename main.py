import argparse
import os
import re
import sys
from math import isfinite
from time import sleep

from dragonseek.checker import MAX_WORKERS, MIN_HOST_DELAY, check_many
from dragonseek.exporters import export
from dragonseek.sites import load_sites


USERNAME_PATTERN = re.compile(r"[A-Za-z0-9._-]{1,40}")
COLORS = {
    "green": "\033[92m",
    "cyan": "\033[96m",
    "gray": "\033[90m",
    "yellow": "\033[93m",
}
RESET = "\033[0m"


def colorize(value: str, color: str, enabled: bool) -> str:
    if not enabled:
        return value
    return f"{COLORS[color]}{value}{RESET}"


def clear_console() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)
        return
    command = "cls" if os.name == "nt" else "clear"
    os.system(command)


def startup_animation(use_color: bool) -> None:
    dragon = (
        "              .\n"
        "             / V\\\n"
        "            / ( )\\\n"
        "           /  V  \\\n"
        "          / DRAGON\\\n"
        "         /__ SEEK __\\\n"
        "        /   /  \\   \\\n"
        "       /___/    \\___\\\n"
    )
    print(colorize(dragon, "green", use_color), end="", flush=True)
    sleep(0.18)

    frames = (
        "[*] decrypting target profile matrix",
        "[*] loading public site nodes",
        "[*] opening threaded search engine",
        "[*] synchronizing network channels",
        "[*] DragonSeek is armed",
    )
    for frame in frames:
        print(f"\r{colorize(frame, 'cyan', use_color)}", end="", flush=True)
        sleep(0.12)
    print()

    divider = "=" * 52
    print(colorize(divider, "green", use_color))
    print(colorize(" DRAGONSEEK", "green", use_color))
    print(colorize(divider, "green", use_color))
    print()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dragonseek",
        description="Check one or more usernames across configured public sites.",
    )
    parser.add_argument(
        "usernames",
        nargs="*",
        help="one or more usernames to check",
    )
    parser.add_argument(
        "-i",
        "--usernames-file",
        help="text file containing one username per line",
    )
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
    parser.add_argument(
        "--no-animation",
        action="store_true",
        help="skip the startup animation",
    )
    return parser


def collect_usernames(
    args: argparse.Namespace,
    parser: argparse.ArgumentParser,
    use_color: bool,
) -> list[str]:
    usernames = list(args.usernames)
    if args.usernames_file:
        try:
            with open(args.usernames_file, encoding="utf-8") as file:
                usernames.extend(
                    line.strip()
                    for line in file
                    if line.strip() and not line.lstrip().startswith("#")
                )
        except (OSError, UnicodeError) as exc:
            parser.error(f"could not read usernames file: {exc}")

    if not usernames:
        prompt = colorize("Usernames (separate with spaces): ", "cyan", use_color)
        try:
            usernames = input(prompt).split()
        except EOFError:
            parser.error("provide at least one username")
    if not usernames:
        parser.error("provide at least one username")

    unique_usernames: list[str] = []
    seen_usernames: set[str] = set()
    for username in usernames:
        if not USERNAME_PATTERN.fullmatch(username):
            parser.error(
                f"invalid username {username!r}; usernames must contain 1-40 "
                "letters, digits, dots, underscores, or hyphens"
            )
        if username not in seen_usernames:
            unique_usernames.append(username)
            seen_usernames.add(username)

    return unique_usernames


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
    clear_console()
    if not args.no_animation:
        startup_animation(use_color)
    usernames = collect_usernames(args, parser, use_color)
    try:
        sites = load_sites()
    except (FileNotFoundError, OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))

    heading = colorize("DragonSeek public profile check", "green", use_color)
    status_colors = {
        "POSSIBLE": "green",
        "NOT_FOUND": "gray",
        "UNKNOWN": "yellow",
    }
    total_possible_profiles = 0
    completed_usernames = 0

    if len(usernames) == 1:
        title = f"{heading}  /  Target: {colorize('@' + usernames[0], 'cyan', use_color)}"
    else:
        title = f"{heading}  /  Batch of {len(usernames)} usernames"
    print(f"\n{title}\n", flush=True)
    username_label = "username" if len(usernames) == 1 else "usernames"
    site_label = "site" if len(sites) == 1 else "sites"
    print(
        f"Scan initialized for {len(usernames)} {username_label} across "
        f"{len(sites)} {site_label}.",
        flush=True,
    )
    print(
        f"Concurrency: {args.workers} threads. "
        f"Per host delay: {args.host_delay:g} seconds. "
        f"Timeout: {args.timeout:g} seconds.\n",
        flush=True,
    )

    def show_result(username: str, item: dict[str, str]) -> None:
        status = item["status"]
        label = colorize(
            f"[{status:<10}]",
            status_colors.get(status, "yellow"),
            use_color,
        )
        username_prefix = (
            f"{colorize('@' + username, 'cyan', use_color)} "
            if len(usernames) > 1
            else ""
        )
        print(f"{username_prefix}{label} {item['site']}", flush=True)

    try:
        for username, results in check_many(
            sites,
            usernames,
            timeout=args.timeout,
            workers=args.workers,
            host_delay=args.host_delay,
            on_result=show_result,
        ):
            report = export(results, username, args.format, args.output)
            possible_profiles = sum(item["status"] == "POSSIBLE" for item in results)
            total_possible_profiles += possible_profiles
            completed_usernames += 1
            if len(usernames) == 1:
                summary_text = f"Possible profiles: {possible_profiles}"
            else:
                summary_text = f"Possible profiles for @{username}: {possible_profiles}"
            summary = colorize(summary_text, "cyan", use_color)
            print(f"\n{summary}")
            print(f"{colorize('Report:', 'cyan', use_color)} {report}")
            if len(usernames) > 1:
                print(
                    f"{colorize('Progress:', 'cyan', use_color)} "
                    f"{completed_usernames}/{len(usernames)} usernames complete"
                )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    if len(usernames) > 1:
        profile_label = "profile" if total_possible_profiles == 1 else "profiles"
        summary = colorize(
            f"Batch complete: {completed_usernames} usernames checked; "
            f"{total_possible_profiles} possible {profile_label} found.",
            "cyan",
            use_color,
        )
        print(f"\n{summary}")


if __name__ == "__main__":
    main()
