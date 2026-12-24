# DragonSeek

DragonSeek checks whether a username might have a public profile across a range of websites. Search one name or a whole list, and get a tidy report for each.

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

Blank lines and lines starting with `#` are skipped, and duplicates are checked only once. Usernames can be 1 to 40 characters long: letters, numbers, `.`, `_` and `-`.

## Options

- `-i`, `--usernames-file`: Load usernames from a file. Default: none.
- `-f`, `--format`: Choose `txt`, `csv`, `json`, `html`, or `md`. Default: `txt`.
- `-o`, `--output`: Set the report folder. Default: `results`.
- `-t`, `--timeout`: Set the request timeout in seconds. Default: `8`.
- `-w`, `--workers`: Set simultaneous checks from 1 to 32. Default: `32`.
- `--host-delay`: Pause between requests to the same host. Minimum: `0.5` seconds. Default: `0.5`.
- `--color`: Choose `auto`, `always`, or `never`. Default: `auto`.

## Reading the results

Each username gets its own timestamped report. Existing files are never overwritten: a suffix is added instead.

- `POSSIBLE`: The profile page responded or redirected.
- `NOT_FOUND`: The site returned 404 or 410.
- `UNKNOWN`: No clear answer is available because of another response or a connection issue.

## Play nice

Up to 32 checks run at once across the whole batch. Requests to the same host stay serialized and wait at least half a second between calls. This improves throughput without bypassing rate limits. Respect each site's terms, and stop if asked.
