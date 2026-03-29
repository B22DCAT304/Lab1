#!/bin/bash
set -e

cd "$HOME"
mkdir -p "$HOME/.local/result"

python3 "$HOME/.local/bin/make_cover.py" --output "$HOME/cover.wav" | tee "$HOME/.local/result/make_cover.log"
ls -l "$HOME/cover.wav" >> "$HOME/.local/result/make_cover.log"
file "$HOME/cover.wav" >> "$HOME/.local/result/make_cover.log"
