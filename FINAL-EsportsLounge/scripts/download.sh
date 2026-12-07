#!/bin/zsh
# Download a video (up to 1080p mp4) into downloads/:  scripts/download.sh "URL"
set -e
cd "${0:A:h}/.."; source ./env.sh
yt-dlp -S "res:1080,vcodec:h264,acodec:m4a" --merge-output-format mp4 -o "downloads/%(title).80s [%(id)s].%(ext)s" "$@"
