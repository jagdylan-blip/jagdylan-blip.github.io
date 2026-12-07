#!/bin/zsh
# Every .MOV/.mp4 in the main folder -> transcripts/ (txt, srt, word-timed json). Skips finished clips.
setopt null_glob; set -e
cd "${0:A:h}/.."; source ./env.sh
for f in *.(MOV|mov|mp4|MP4); do
  [[ -f "transcripts/${f:r}.json" ]] && continue
  echo ">> $f"
  mlx_whisper "$f" --model mlx-community/whisper-large-v3-turbo --language en \
    --word-timestamps True --condition-on-previous-text False --hallucination-silence-threshold 1 --output-dir transcripts --output-format all --output-name "${f:r}"
done
