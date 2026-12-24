#!/data/data/com.termux/files/usr/bin/bash

set -euo pipefail

pkg update -y
pkg install -y python python-pip

python -m pip install requests

printf "\nDragonSeek was installed successfully.\n"
