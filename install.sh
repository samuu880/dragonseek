
#!/data/data/com.termux/files/usr/bin/bash

set -e

pkg update -y
pkg install -y python

python -m pip install -r requirements.txt

printf "\nDragonSeek installato correttamente!\n"
printf "Avvio: python main.py username\n"
