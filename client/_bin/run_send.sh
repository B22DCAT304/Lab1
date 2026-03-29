#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/send_files.py" \
  --host server \
  --port 5001 \
  --files "$HOME/cover.wav" "$HOME/stego.wav" | tee "$HOME/.local/result/send.log"
