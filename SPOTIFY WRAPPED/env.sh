# Source this to put the project's video tools on PATH:  source env.sh
_ROOT="${0:A:h}"; [[ -n "$BASH_SOURCE" ]] && _ROOT="$(cd "$(dirname "$BASH_SOURCE")" && pwd)"
export PATH="$_ROOT/tools/node/bin:$_ROOT/.venv/bin:$_ROOT/project/node_modules/.bin:$PATH"
echo "Video tools ready: ffmpeg, ffprobe, whisper, mlx_whisper, yt-dlp, node, hyperframes"
