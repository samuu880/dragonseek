
import os
import sys
import time

ART = [
    "                     /                 ",
    "            /       /                  ",
    "       ____/^^^^^^^\\____               ",
    "      /   _    _       \\               ",
    "     /   (o)  (o)       \\____          ",
    "    |        __              \\         ",
    "    |   \\___/  \\___/          >        ",
    "     \\       DRAGON          /         ",
    "      \\_____________________/          ",
    "           /  /   \\  \\                  ",
    "          /__/     \\__\\                ",
    "           /         \\                  "
]

def show():
    os.system("clear" if os.name == "posix" else "cls")

    colors = [
        "\033[96m",
        "\033[95m",
        "\033[94m",
        "\033[36m"
    ]

    for i, line in enumerate(ART):
        color = colors[i % len(colors)]
        print(color + line + "\033[0m")
        sys.stdout.flush()
        time.sleep(0.06)

    print("\n\033[1;97m       D R A G O N S E E K\033[0m")
    print("\033[90m      PUBLIC USERNAME SEARCH\033[0m\n")
