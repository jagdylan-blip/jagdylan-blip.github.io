# Esports Lounge video

Original clips stay in this main folder. Tools live in `~/.video-tools`.

| Do this | Command |
|---|---|
| Make 1080x1920 editing copies | `scripts/make_proxies.sh` |
| Transcribe the clips | `scripts/transcribe.sh` |
| Download a video | `scripts/download.sh "URL"` |
| Find the cuts in a video | `source env.sh && scenedetect -i "downloads/FILE.mp4" -o build detect-content list-scenes` |
| Use the tools directly | `source env.sh` |
| Preview motion graphics | `source env.sh && cd motion && hyperframes preview` |
| Render motion graphics | `source env.sh && cd motion && hyperframes render -o ../exports/graphics.mp4` |

Git ignores footage and exports, except exports named `*_web.mp4` and `.srt` captions.

## Reference videos

Double-click `Vote on references.command` to vote on screenshots. Votes save to `references/votes.json`.
To add more videos, put them in `references/videos` and run `scripts/review/grab_frames.sh`.
