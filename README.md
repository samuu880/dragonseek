<div align="center">

<img src="dragonseek.png" alt="DragonSeek Logo" width="180">

DragonSeek

One username. Multiple platforms. One search.

!Python !Platform !Reports

Quick start · Usage · Options · Results

</div>

DragonSeek helps you discover where a username may have a public presence across multiple websites. Search individual usernames or process entire lists, then export clean, organized reports in your preferred format.

[!WARNING]
A match is only an indication that a profile may exist. It does not verify the identity or ownership of an account.
Quick start

You'll need Python 3.10+ and the requests library.

bash
python -m pip install requests
python main.py alice

[!TIP]
Using Termux? Run the included installer:
bash install.sh
Usage

Search multiple usernames in one go:

bash
python main.py alice bob carol


Load usernames from a text file (one per line):

bash
python main.py --usernames-file usernames.txt


Combine both methods and customize the output:

bash
python main.py alice -i usernames.txt -f csv -o reports


You can also launch DragonSeek without arguments and enter usernames interactively, separated by spaces.

Input rules:

Empty lines and lines beginning with # are ignored.
Duplicate usernames are automatically removed.
Valid usernames must be 1–40 characters long and may contain letters, numbers, ., _ and -.
Options
Option	Description	Default
-i, --usernames-file	Read usernames from a file	none
-f, --format	Report format: txt, csv, json, html or md	txt
-o, --output	Directory where reports are saved	results
-t, --timeout	Maximum request timeout (seconds)	8
-w, --workers	Number of concurrent checks (1–32)	32
--host-delay	Minimum delay between requests to the same host (seconds)	0.5
--color	Terminal colors: auto, always or never	auto
--no-animation	Disable the startup console animation	disabled
Results

Every username gets its own timestamped report. Reports are saved without overwriting existing files; if a filename is already taken, DragonSeek automatically adds a suffix.

Each check returns one of three statuses:

Status	Meaning
POSSIBLE	The profile page responded or redirected.
NOT_FOUND	The website returned HTTP 404 or 410.
UNKNOWN	No reliable result was obtained due to another response or a connection issue.

Reports can be exported as txt, csv, json, html or md, making results easy to read, share and process.

Responsible use

DragonSeek can run up to 32 checks concurrently across a batch. Requests to the same host are handled sequentially, with a minimum delay of 0.5 seconds between them.

This helps keep searches efficient, but it does not bypass website rate limits or access restrictions.

[!IMPORTANT]
Use DragonSeek responsibly. Respect each website's terms of service, follow its restrictions and stop using the tool if requested.

</div>
