#!/bin/zsh
# Every .MOV/.mp4 in the main folder -> proxies/ as 1080x1920, 30fps H.264. Skips finished clips.
setopt null_glob; set -e
cd "${0:A:h}/.."; source ./env.sh
for f in *.(MOV|mov|mp4|MP4); do
  out="proxies/${f:r}.mp4"; [[ -f "$out" ]] && continue
  echo ">> $f"
  trc=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of default=nw=1:nk=1 "$f" | head -1)
  tm=""  # iPhone HDR clips are tone-mapped to match SDR ones
  [[ "$trc" == arib-std-b67 ]] && tm="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,"
  ffmpeg -nostdin -v error -y -i "$f" -map 0:v:0 -map '0:a:0?' \
    -vf "${tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "proxies/.part.mp4"
  mv proxies/.part.mp4 "$out"
done
