#!/bin/zsh
# Double-click to open the voting page. Keep this window open while you vote.
cd "${0:A:h}"; source ./env.sh
(sleep 1; open http://localhost:8731) &
python scripts/review/server.py
