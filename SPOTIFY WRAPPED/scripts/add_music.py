#!/usr/bin/env python3
"""Lay the music bed under a rendered export, ducked under the dialogue. The video stream is copied, not re-encoded.

  exports/wrapped_unl_2026.mp4      -> exports/wrapped_unl_2026_music.mp4
  exports/wrapped_unl_2026_web.mp4  -> exports/wrapped_unl_2026_web_music.mp4

Usage:  .venv/bin/python scripts/add_music.py [--music-db -10]
Run scripts/make_music.py first (it writes music_sfx/wrapped_bed.wav).
"""
import json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.path.join(ROOT, ".venv/bin/ffmpeg")
BED = os.path.join(ROOT, "music_sfx/wrapped_bed.wav")
MUSIC_DB = float(sys.argv[sys.argv.index("--music-db") + 1]) if "--music-db" in sys.argv else -10.0

# lift the music where nobody talks: the title card (the drop) and the end card
tl = json.load(open(os.path.join(ROOT, "project/build/timeline.json")))
LIFT = "+".join("between(t,%.2f,%.2f)" % (o["at"] - 0.1, o["at"] + o["dur"] + 0.5)
                for o in tl["overlays"] if o["type"] in ("title", "end"))

if not os.path.exists(BED):
    sys.exit("No music bed yet: run scripts/make_music.py first")

FC = (
    # music: set level, carve a little room in the voice band
    "[1:a]aresample=48000,volume=%.1fdB,volume=6dB:enable='%s',highpass=f=40,bass=g=-3:f=110,equalizer=f=2200:t=q:w=1.2:g=-4,equalizer=f=350:t=q:w=1:g=-2[m];"
    "[0:a]aresample=48000,asplit=2[d][key];"
    # duck the music whenever someone is talking
    "[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=500:knee=6[md];"
    "[d][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-2.2:LRA=11,aresample=48000[a]"
) % (MUSIC_DB, LIFT)

for name in ("wrapped_unl_2026", "wrapped_unl_2026_web"):
    src = os.path.join(ROOT, "exports", name + ".mp4")
    if not os.path.exists(src):
        continue
    dst = os.path.join(ROOT, "exports", name + "_music.mp4")
    r = subprocess.run([FF, "-v", "error", "-y", "-i", src, "-i", BED, "-filter_complex", FC,
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", dst], capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    print("wrote", dst)
