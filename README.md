# DragonSeek

DragonSeek checks whether a username may have a public profile on the sites listed in `sites.json`. Check one username or run a batch, then save a separate report for each username.

The results are only clues: they do not confirm that a profile belongs to a particular person.

## Requirements

- Python 3.10 or newer
- `requests`

## Installation

Install the dependency from the project directory:

```bash
python -m pip install requests
```

On Termux, you can also run the included installer:

```bash
bash install.sh
```

## Usage

Pass one or more usernames:

```bash
python main.py alice
python main.py alice bob carol
```

Or put one username per line in a text file and pass it with `--usernames-file`:

```text
alice
bob
carol
```

```bash
python main.py --usernames-file usernames.txt
```

You can combine command-line usernames and a file. Blank lines and lines beginning with `#` in the file are ignored; duplicate usernames are checked once.

```bash
python main.py alice --usernames-file usernames.txt --format csv --output reports
```

If you start DragonSeek without usernames or a file, it prompts for usernames separated by spaces.

### Options

| Option | Description |
|---|---|
| `-i`, `--usernames-file` | Read usernames from a text file, one per line |
| `-f`, `--format` | Report format: `txt`, `csv`, `json`, `html`, or `md` (default: `txt`) |
| `-o`, `--output` | Folder for reports (default: `results`) |
| `-t`, `--timeout` | Request timeout in seconds (default: `8`) |
| `-w`, `--workers` | Maximum concurrent checks, from 1 to 10 (default: `10`) |
| `--host-delay` | Minimum delay between requests to the same host, in seconds (default: `1`) |
| `--color` | Color mode: `auto`, `always`, or `never` (default: `auto`) |

Usernames must be 1–40 characters and may contain letters, numbers, dots, underscores, or hyphens.

## Reports and results

DragonSeek saves one timestamped report per username in the output folder. If a report filename already exists, it adds a suffix instead of overwriting the existing report.

| Status | Meaning |
|---|---|
| `POSSIBLE` | The profile URL returned a successful or redirect response |
| `NOT_FOUND` | The site returned HTTP 404 or 410 |
| `UNKNOWN` | Another response or a connection problem prevented a clear result |

## Request handling

DragonSeek uses a single worker pool for the whole batch, with at most 10 checks running at once. This limit applies across usernames and sites, rather than creating a separate pool for every username. Requests to the same host are serialized and spaced by at least one second by default. You can increase that delay with `--host-delay`; it cannot be set below one second.

Concurrency can speed up checks across different hosts, but it does not bypass rate limits. Follow each site's terms and stop scanning if asked.
