
import os
import csv
import json
import html
from datetime import datetime


def export(items, username, fmt, folder="results"):
    os.makedirs(folder, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{username}_{timestamp}.{fmt}"
    path = os.path.join(folder, filename)

    if fmt == "json":
        with open(path, "w", encoding="utf-8") as file:
            json.dump(items, file, indent=4, ensure_ascii=False)

    elif fmt == "csv":
        if items:
            with open(path, "w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=items[0].keys()
                )
                writer.writeheader()
                writer.writerows(items)

    elif fmt == "txt":
        with open(path, "w", encoding="utf-8") as file:
            for item in items:
                file.write(
                    f"{item.get('site', '')} | "
                    f"{item.get('status', '')} | "
                    f"{item.get('url', '')}\n"
                )

    elif fmt == "md":
        with open(path, "w", encoding="utf-8") as file:
            file.write(f"# DragonSeek report: {username}\n\n")
            file.write("| Site | Status | URL |\n")
            file.write("|---|---|---|\n")

            for item in items:
                file.write(
                    f"| {item.get('site', '')} "
                    f"| {item.get('status', '')} "
                    f"| {item.get('url', '')} |\n"
                )

    elif fmt == "html":
        with open(path, "w", encoding="utf-8") as file:
            file.write(
                "<!DOCTYPE html><html><head>"
                "<meta charset='UTF-8'>"
                f"<title>DragonSeek - {html.escape(username)}</title>"
                "</head><body>"
                f"<h1>DragonSeek Report: {html.escape(username)}</h1>"
                "<table border='1'><tr>"
                "<th>Site</th><th>Status</th><th>URL</th>"
                "</tr>"
            )

            for item in items:
                file.write("<tr>")
                for key in ("site", "status", "url"):
                    value = html.escape(str(item.get(key, "")))
                    file.write(f"<td>{value}</td>")
                file.write("</tr>")

            file.write("</table></body></html>")

    else:
        raise ValueError(f"Formato non supportato: {fmt}")

    return path
