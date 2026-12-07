"""The audio edit: (source, in, out) seconds. H = host IMG_7518, W = Wyatt IMG_7500. Snapped to 30 fps."""
FPS = 30
RAW = [
 ("H",1.22,4.92),("H",5.13,10.90),
 ("H",13.68,16.10),("H",16.68,21.78),("H",22.08,26.76),("H",27.02,27.63),("H",28.27,29.20),("H",29.72,32.00),
 ("H",33.36,35.46),("H",35.76,47.14),
 ("H",48.93,51.76),("H",52.38,57.18),("H",57.38,63.90),
 ("W",11.55,22.35),
 ("H",65.40,72.84),("H",73.55,80.90),("H",82.40,83.98),("H",84.28,85.20),
 ("H",87.00,89.42),("H",89.72,92.94),("H",93.14,94.76),("H",95.02,97.10),("H",97.36,99.21),("H",100.06,103.94),
 ("H",105.12,109.88),("H",110.66,113.00),
]
SEGS, t = [], 0            # (source, in_seconds, start_frame, n_frames)
for src, a, b in RAW:
    n = round((b - a) * FPS)
    SEGS.append((src, a, t, n)); t += n
TOTAL = t

def frame(src, sec):
    """Edited frame for a source time (inside a cut: start of the next segment)."""
    for s, a, f, n in SEGS:
        if s == src and sec < a + n / FPS:
            return f + max(0, round((sec - a) * FPS))
    raise ValueError((src, sec))
