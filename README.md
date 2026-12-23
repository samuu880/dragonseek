# DragonSeek

DragonSeek is a lightweight username search tool for Python and Termux. It checks
the public profile URLs configured in `sites.json` and exports the results in
TXT, CSV, JSON, HTML, or Markdown format.

## Requirements

- Python 3.10 or newer
- The `requests` package

## Installation

```sh
python -m pip install -r requirements.txt
```

On Termux, the included installer can prepare the environment:

```sh
bash install.sh
```

## Usage

```sh
python main.py alice
python main.py alice --format csv --output reports
python main.py alice --timeout 5 --workers 20
```

The username may contain letters, numbers, dots, underscores, and hyphens. It
must be between 1 and 40 characters long.

## Output

Reports are written to the selected output directory. The filename includes the
username and a timestamp.

- `POSSIBLE`: the site returned a successful or redirect response
- `NOT_FOUND`: the site explicitly returned 404 or 410
- `UNKNOWN`: the site returned another status or could not be reached

These checks are indicators only. They cannot guarantee that a profile belongs
to a particular person.
