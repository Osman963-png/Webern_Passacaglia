#!/usr/bin/env zsh
set -e
cd "$(dirname "$0")"

afplay passacaglia_pitagoras.wav &
AUDIO_PID=$!

python3 Webern_passacaglia_3d_audio.py
kill "$AUDIO_PID" 2>/dev/null || true
