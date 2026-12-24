<div align="center">

<img src="dragonseek.png" alt="dragonseek" width="180">

# DragonSeek

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20Termux%20%7C%20Windows%20%7C%20macOS-lightgrey)
![Reports](https://img.shields.io/badge/Reports-TXT%20%7C%20CSV%20%7C%20JSON%20%7C%20HTML%20%7C%20MD-green)

[Quick start](#quick-start) · [Usage](#usage) · [Options](#options) · [Results](#results)

</div>

DragonSeek helps you find where a username may have a public presence across multiple websites. Search a single username or process an entire list, then generate clean reports in your preferred format.

> [!WARNING]
> A match is only an indication that a profile may exist. It does not confirm the identity or ownership of an account.

## Quick start

Requires **Python 3.10+** and the `requests` library.

```bash
python -m pip install requests
python main.py alice
```

> [!TIP]
> On Termux, you can use the included installer:
>
> ```bash
> bash install.sh
> ```

## Usage

Search multiple usernames:

```bash
python main.py alice bob carol
```

Load usernames from a file (one per line):

```bash
python main.py --usernames-file usernames.txt
```

Combine both methods, export to CSV and choose an output folder:

```bash
python main.py alice -i usernames.txt -f csv -o reports
```

Run DragonSeek without arguments to enter usernames interactively, separated by spaces.

### Input rules

- Empty lines and lines starting with `#` are ignored.
- Duplicate usernames are checked only once.
- Usernames must be 1–40 characters and can contain letters, numbers, `.`, `_` and `-`.

## Options

| Option | Description | Default |
| --- | --- | --- |
| `-i`, `--usernames-file` | Load usernames from a file | none |
| `-f`, `--format` | `txt`, `csv`, `json`, `html` or `md` | `txt` |
| `-o`, `--output` | Directory for generated reports | `results` |
| `-t`, `--timeout` | Request timeout (seconds) | `8` |
| `-w`, `--workers` | Concurrent checks (1–32) | `32` |
| `--host-delay` | Minimum delay between requests to the same host (seconds) | `0.5` |
| `--color` | Terminal colors: `auto`, `always` or `never` | `auto` |
| `--no-animation` | Disable the startup console animation | disabled |

## Results

Each username gets its own timestamped report. Existing files are never overwritten; DragonSeek automatically adds a suffix when a filename is already in use.

| Status | Meaning |
| --- | --- |
| `POSSIBLE` | The profile page responded or redirected. |
| `NOT_FOUND` | The website returned HTTP 404 or 410. |
| `UNKNOWN` | No clear result due to another response or a connection issue. |

Available export formats: `txt`, `csv`, `json`, `html` and `md`.

## Responsible use

DragonSeek runs up to 32 checks concurrently across the entire batch. Requests to the same host are handled sequentially, with a minimum delay of 0.5 seconds between requests.

> [!IMPORTANT]
> Respect each website's terms of service and access restrictions. Stop using the tool if requested.
