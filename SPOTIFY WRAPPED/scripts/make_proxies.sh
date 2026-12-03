#!/bin/zsh
# Normalize every raw clip to 1080x1920, 30fps, SDR Rec.709, H.264 + 48k AAC -> footage/proxies/
# HLG (iPhone HDR) clips are tone-mapped so they match the SDR clips.
cd "${0:A:h}/.."; source ./env.sh >/dev/null
for f in footage/raw/*.(mp4|mov|MOV); do
  out="footage/proxies/${f:t:r}.mp4"; [[ -f "$out" ]] && continue
  trc=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of default=nw=1:nk=1 "$f" | head -1)
  if [[ "$trc" == arib-std-b67 ]]; then
    tm="zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,"
  else tm=""; fi
  echo ">> ${f:t} ($trc)"
  ffmpeg -v error -stats -y -i "$f" -vf "${tm}scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -c:v libx264 -preset medium -crf 18 -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$out"
done
