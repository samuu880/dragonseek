#!/data/data/com.termux/files/usr/bin/bash

set -e

pkg update -y
pkg install -y python

python -m pip install requests

printf "\nDragonSeek was installed successfully.\n"
