#!/bin/zsh
# Transcribe every clip in footage/raw with Whisper (large-v3-turbo via MLX), word-level timestamps.
cd "${0:A:h}/.."
export PATH="$PWD/tools/node/bin:$PWD/.venv/bin:$PATH"
for f in footage/raw/*.(mp4|mov|MOV); do
  name="${f:t:r}"
  [[ -f "transcripts/$name.json" ]] && continue
  echo ">> $name"
  mlx_whisper "$f" --model mlx-community/whisper-large-v3-turbo --language en \
    --word-timestamps True --output-dir transcripts --output-format all --output-name "$name"
done
echo DONE
