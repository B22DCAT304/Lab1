#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/embed.py" \
  --input "$HOME/cover.wav" \
  --secret "$HOME/secret.txt" \
  --key "$HOME/key.txt" \
  --output "$HOME/stego.wav" | tee "$HOME/.local/result/embed.log"

ls -l "$HOME/stego.wav" >> "$HOME/.local/result/embed.log"
file "$HOME/stego.wav" >> "$HOME/.local/result/embed.log"
