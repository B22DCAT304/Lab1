#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/extract.py" \
  --cover "$HOME/inbox/cover.wav" \
  --stego "$HOME/inbox/stego.wav" \
  --key "$HOME/key.txt" \
  --output "$HOME/.local/result/recovered.txt" | tee "$HOME/.local/result/extract.log"

cat "$HOME/.local/result/recovered.txt" >> "$HOME/.local/result/extract.log"
