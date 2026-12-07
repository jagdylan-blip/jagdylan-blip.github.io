#!/bin/zsh
# One screenshot per second of every video in references/videos -> references/frames/<video>/000.jpg, 001.jpg...
setopt null_glob; set -e
cd "${0:A:h}/../.."; source ./env.sh
for f in references/videos/*.mp4; do
  d="references/frames/${f:t:r}"; [[ -d "$d" ]] && continue
  rm -rf "$d.part"; mkdir -p "$d.part"
  ffmpeg -nostdin -v error -i "$f" -vf "select='isnan(prev_selected_t)+gt(floor(t),floor(prev_selected_t))'" \
    -fps_mode vfr -start_number 0 -q:v 3 "$d.part/%03d.jpg"
  mv "$d.part" "$d"; echo "${f:t:r}: $(ls "$d" | wc -l | tr -d ' ') screenshots"
done
