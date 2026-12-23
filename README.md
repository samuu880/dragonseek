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
python main.py user
python main.py user --format csv --output reports
<<<<<<< HEAD
python main.py user --timeout 5 --workers 5 --host-delay 1
python main.py user --color always
```

Terminal colors are enabled automatically in interactive terminals. Use
`--color never` to disable them or `--color always` to force them.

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

Requests run concurrently across sites, with a maximum of five workers and at
least one second between requests to the same host. This conservative pacing
reduces load but cannot guarantee that a site will not rate-limit or block a
request. Respect each site's terms and stop scanning if asked.
