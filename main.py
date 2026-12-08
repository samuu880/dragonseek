
import argparse
import re
import time

from dragonseek.banner import show
from dragonseek.checker import check
from dragonseek.exporters import export
from dragonseek.sites import load_sites


def main():
    parser = argparse.ArgumentParser(
            prog="dragonseek",
                    description="DragonSeek, Public Username Search"
                        )

                            parser.add_argument("username", nargs="?")
                                parser.add_argument(
                                        "-f", "--format",
                                                choices=["txt", "csv", "json", "html", "md"],
                                                        default="txt"
                                                            )
                                                                parser.add_argument("-o", "--output", default="results")
                                                                    parser.add_argument("-t", "--timeout", type=float, default=8)
                                                                        parser.add_argument("--plain", action="store_true")

                                                                            args = parser.parse_args()

                                                                                if args.timeout <= 0:
                                                                                        parser.error("Il timeout deve essere maggiore di zero.")

                                                                                            if not args.plain:
                                                                                                    show()

                                                                                                        username = args.username or input(
                                                                                                                "\033[96mUsername: \033[0m"
                                                                                                                    ).strip()

                                                                                                                        if not re.fullmatch(r"[A-Za-z0-9._-]{1,40}", username):
                                                                                                                                parser.error("Username non valido.")

                                                                                                                                    sites = load_sites()
                                                                                                                                        results = []

                                                                                                                                            print(f"\n\033[95mDRAGONSEEK\033[0m | @{username}\n")

                                                                                                                                                for site in sites:
                                                                                                                                                        item = check(site, username, args.timeout)
                                                                                                                                                                results.append(item)

                                                                                                                                                                        colors = {
                                                                                                                                                                                    "POSSIBLE": "\033[92m",
                                                                                                                                                                                                "NOT_FOUND": "\033[90m",
                                                                                                                                                                                                            "UNKNOWN": "\033[93m"
                                                                                                                                                                                                                    }

                                                                                                                                                                                                                            color = colors[item["status"]]

                                                                                                                                                                                                                                    print(
                                                                                                                                                                                                                                                f"{color}[{item['status']:<10}]\033[0m "
                                                                                                                                                                                                                                                            f"{item['site']}"
                                                                                                                                                                                                                                                                    )

                                                                                                                                                                                                                                                                            time.sleep(0.2)

                                                                                                                                                                                                                                                                                report = export(
                                                                                                                                                                                                                                                                                        results,
                                                                                                                                                                                                                                                                                                username,
                                                                                                                                                                                                                                                                                                        args.format,
                                                                                                                                                                                                                                                                                                                args.output
                                                                                                                                                                                                                                                                                                                    )

                                                                                                                                                                                                                                                                                                                        found = sum(
                                                                                                                                                                                                                                                                                                                                item["status"] == "POSSIBLE"
                                                                                                                                                                                                                                                                                                                                        for item in results
                                                                                                                                                                                                                                                                                                                                            )

                                                                                                                                                                                                                                                                                                                                                print(f"\n\033[96mPossibili profili: {found}\033[0m")
                                                                                                                                                                                                                                                                                                                                                    print(f"\033[96mReport: {report}\033[0m")


                                                                                                                                                                                                                                                                                                                                                    if __name__ == "__main__":
                                                                                                                                                                                                                                                                                                                                                        main()
