import csv
import html
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable, Mapping

FORMATS = {"txt", "csv", "json", "html", "md"}


def _safe_filename(value: str) -> str:
    cleaned = re.sub(r"[^\w.-]+", "_", value, flags=re.UNICODE).strip("._")
    return cleaned or "username"


def _markdown(value: object) -> str:
    return str(value).replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")

def export(
    items: Iterable[Mapping[str, object]],
    username: str,
    fmt: str,
    folder: str | Path = "results",
) -> Path:
    fmt = fmt.lower().lstrip(".")
    if fmt not in FORMATS:
        raise ValueError(f"Unsupported report format: {fmt}")

    rows = list(items)
    output_folder = Path(folder)
    output_folder.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{_safe_filename(username)}_{timestamp}"
    path = output_folder / f"{filename}.{fmt}"
    suffix = 2
    while path.exists():
        path = output_folder / f"{filename}_{suffix}.{fmt}"
        suffix += 1

    if fmt == "json":
        with path.open("w", encoding="utf-8") as file:
            json.dump(rows, file, indent=2, ensure_ascii=False)

    elif fmt == "csv":
        fieldnames = ("site", "status", "url")
        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(
                {key: item.get(key, "") for key in fieldnames}
                for item in rows
            )

    elif fmt == "txt":
        with path.open("w", encoding="utf-8") as file:
            for item in rows:
                file.write(
                    f"{item.get('site', '')} | "
                    f"{item.get('status', '')} | "
                    f"{item.get('url', '')}\n"
                )

    elif fmt == "md":
        with path.open("w", encoding="utf-8") as file:
            file.write(f"# DragonSeek report: {_markdown(username)}\n\n")
            file.write("| Site | Status | URL |\n")
            file.write("|---|---|---|\n")
            for item in rows:
                file.write(
                    f"| {_markdown(item.get('site', ''))} "
                    f"| {_markdown(item.get('status', ''))} "
                    f"| {_markdown(item.get('url', ''))} |\n"
                )

    else:
        escaped_username = html.escape(username)
        with path.open("w", encoding="utf-8") as file:
            file.write(
                "<!DOCTYPE html>\n"
                "<html lang=\"en\">\n"
                "<head>\n"
                "  <meta charset=\"UTF-8\">\n"
                '  <meta name="viewport" content="width=device-width, initial-scale=1">\n'
                f"  <title>DragonSeek: {escaped_username}</title>\n"
                "</head>\n"
                "<body>\n"
                f"  <h1>DragonSeek Report: {escaped_username}</h1>\n"
                "  <table>\n"
                "    <thead><tr><th>Site</th><th>Status</th><th>URL</th></tr></thead>\n"
                "    <tbody>\n"
            )
            for item in rows:
                values = (
                    html.escape(str(item.get(key, "")))
                    for key in ("site", "status", "url")
                )
                file.write("      <tr>")
                file.write("".join(f"<td>{value}</td>" for value in values))
                file.write("</tr>\n")
            file.write("    </tbody>\n  </table>\n</body>\n</html>\n")

    return path
