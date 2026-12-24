# DragonSeek

DragonSeek checks whether a username might have a public profile across a range of websites. Search one name or a whole list, and get a tidy report for each.

> A match is a clue, not proof. It doesn't confirm who owns the profile.

## Quick start

You need **Python 3.10+** and `requests`.

```bash
python -m pip install requests
python main.py alice
```

On Termux, you can run the installer instead: `bash install.sh`

## Search your way

```bash
# Several usernames at once
python main.py alice bob carol

# From a file (one username per line)
python main.py --usernames-file usernames.txt

# Mix both, export to CSV, choose the folder
python main.py alice -i usernames.txt -f csv -o reports
```

Run it with no usernames and it will simply ask you (separate them with spaces).

Blank lines and lines starting with `#` are skipped, and duplicates are checked only once. Usernames can be 1–40 characters: letters, numbers, `.`, `_` and `-`.

## Options

| Option | What it does | Default |
|---|---|---|
| `-i`, `--usernames-file` | Load usernames from a file | none |
| `-f`, `--format` | `txt`, `csv`, `json`, `html` or `md` | `txt` |
| `-o`, `--output` | Report folder | `results` |
| `-t`, `--timeout` | Request timeout (seconds) | `8` |
| `-w`, `--workers` | Simultaneous checks (1–10) | `10` |
| `--host-delay` | Pause between requests to the same host (min. 1s) | `1` |
| `--color` | `auto`, `always` or `never` | `auto` |

## Reading the results

Each username gets its own timestamped report. Existing files are never overwritten: a suffix is added instead.

| Status | Meaning |
|---|---|
| `POSSIBLE` | The profile page responded or redirected |
| `NOT_FOUND` | The site returned 404 or 410 |
| `UNKNOWN` | No clear answer (other response or connection issue) |

## Play nice

Up to 10 checks run at once across the whole batch, while requests to the same host go one at a time, at least a second apart. This speeds things up but **doesn't bypass rate limits**. Respect each site's terms, and stop if asked.