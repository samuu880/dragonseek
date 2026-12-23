# DragonSeek

**DragonSeek** is a lightweight Python username checker for Linux and Termux. It checks publicly accessible profile URLs defined in `sites.json` and exports results in TXT, CSV, JSON, HTML, or Markdown.

## Requirements

- Python 3.10+
- `requests`

## Installation

```bash
python -m pip install -r requirements.txt
```

For Termux, use the included installer:

```bash
bash install.sh
```

## Usage

```bash
python main.py <username> [options]
```

Examples:

```bash
python main.py user
python main.py user --format csv --output reports
python main.py user --timeout 5 --workers 5 --host-delay 1
python main.py user --color always
```

### Options

| Option | Description |
|---|---|
| `--format` | Export format (TXT, CSV, JSON, HTML, MD) |
| `--output` | Report destination directory |
| `--timeout` | Request timeout |
| `--workers` | Maximum concurrent workers (up to 5) |
| `--host-delay` | Minimum delay between requests to the same host |
| `--color` | Color mode (`auto`, `always`, `never`) |

Colors are enabled automatically in interactive terminals. Use `--color never` to disable them or `--color always` to force them.

Usernames must be 1–40 characters long and may contain letters, numbers, dots, underscores, and hyphens.

## Results

Reports are saved in the selected output directory with a username-based filename and timestamp.

| Status | Meaning |
|---|---|
| `POSSIBLE` | Successful or redirect response |
| `NOT_FOUND` | Explicit HTTP 404 or 410 response |
| `UNKNOWN` | Other HTTP status or connection failure |

Results are indicative only and do not verify profile ownership or identity.

## Request Handling

DragonSeek checks multiple sites concurrently, using a maximum of five workers and a minimum one-second delay between requests to the same host.

This conservative approach helps reduce server load but does not prevent rate limits or blocks. Always respect website terms of service and stop scanning if requested.