import os
import sys
from time import sleep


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
        command = "cls" if os.name == "nt" else "clear"
        os.system(command)


def startup_animation(use_color: bool) -> None:
    logo = (
        "              /\\                 \n"
        "             /  \\        DRAGON  \n"
        "            / /\\ \\       SEEK    \n"
        "           /_/  \\_\\              \n"
    )
    print(colorize(logo, "green", use_color), flush=True)

    stages = (
        "Loading site directory",
        "Preparing concurrent checks",
        "Search engine ready",
    )
    width = 18
    for index, stage in enumerate(stages, start=1):
        progress = "#" * (width * index // len(stages))
        bar = f"[{progress:<{width}}]"
        print(
            f"\r{colorize(f'{stage:<30}', 'cyan', use_color)} "
            f"{colorize(bar, 'green', use_color)}",
            end="",
            flush=True,
        )
        sleep(0.08)
    print("\n")
