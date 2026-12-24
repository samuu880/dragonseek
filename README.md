<div align="center">

# DragonSeek

**One username, many places to look.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Termux-supported-000000?logo=android&logoColor=white)
![Reports](https://img.shields.io/badge/reports-txt%20%7C%20csv%20%7C%20json%20%7C%20html%20%7C%20md-blue)

[Quick start](#quick-start) · [Usage](#usage) · [Options](#options) · [Results](#results)

</div>

---

DragonSeek checks whether a username might have a public profile across a range of websites. Search one name or a whole list, and get a tidy report for each.

> [!WARNING]
> A match is a clue, not proof. It doesn't confirm who owns the profile.

## Quick start

Requires **Python 3.10+** and `requests`.

```bash
python -m pip install requests
python main.py alice
```

> [!TIP]
> On Termux, you can run the installer instead: `bash install.sh`

## Usage

```bash
# Several usernames at once
python main.py alice bob carol

# From a file (one username per line)
python main.py --usernames-file usernames.txt

# Mix both, export to CSV, choose the folder
python main.py alice -i usernames.txt -f csv -o reports
```

Run it with no usernames and it will ask you for them (separated by spaces).

- Blank lines and lines starting with `#` are skipped
- Duplicates are checked only once
- Usernames can be 1–40 characters: letters, numbers, `.`, `_` and `-`

## Options

| Option | Description | Default |
|---|---|---|
| `-i`, `--usernames-file` | Load usernames from a file | none |
| `-f`, `--format` | `txt`, `csv`, `json`, `html` or `md` | `txt` |
| `-o`, `--output` | Report folder | `results` |
| `-t`, `--timeout` | Request timeout (seconds) | `8` |
| `-w`, `--workers` | Simultaneous checks (1 to 32) | `32` |
| `--host-delay` | Pause between requests to the same host (min. 0.5s) | `0.5` |
| `--color` | `auto`, `always` or `never` | `auto` |
| `--no-animation` | Skip the startup console animation | disabled |

## Results

Each username gets its own timestamped report. Existing files are never overwritten: a suffix is added instead.

| Status | Meaning |
|---|---|
| `POSSIBLE` | The profile page responded or redirected |
| `NOT_FOUND` | The site returned 404 or 410 |
| `UNKNOWN` | No clear answer (other response or connection issue) |

## Responsible use

Up to 32 checks run at once across the whole batch, while requests to the same host go one at a time, at least half a second apart. This speeds things up but **doesn't bypass rate limits**.

> [!IMPORTANT]
> Respect each site's terms, and stop if asked.
