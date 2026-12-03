#!/usr/bin/env python3
"""Compose an original, royalty-free music bed for the edit (no samples, all synthesized).

Upbeat synth-pop, 120 BPM, Am-F-C-G. The arrangement is timed to project/build/timeline.json:
  intro (filtered pad + hats + riser)  ->  DROP on the title card
  full groove (drums, bass, pad, pluck arp)  ->  stripped-down under the closer  ->  final hit on the end card

Usage:  .venv/bin/python scripts/make_music.py      writes music_sfx/wrapped_bed.wav
"""
import json, os, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
BPM = 120.0
BEAT = 60.0 / BPM
BAR = 4 * BEAT
rng = np.random.default_rng(304)

tl = json.load(open(os.path.join(ROOT, "project/build/timeline.json")))
TOTAL = tl["total"]
DROP = next(o["at"] for o in tl["overlays"] if o["type"] == "title")
END = next(o["at"] for o in tl["overlays"] if o["type"] == "end")
CLOSER = next(c["at"] for c in tl["chapters"] if not c["name"])

N = int((TOTAL + 0.05) * SR)
mixL = np.zeros(N); mixR = np.zeros(N)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12.0)


def place(sig, t, pan=0.0, gain=1.0):
    """Add a mono (or (2,n) stereo) signal at time t seconds."""
    i = int(round(t * SR))
    if i >= N or i + (sig.shape[-1]) <= 0:
        return
    if sig.ndim == 1:
        l = sig * gain * np.sqrt(0.5 * (1 - pan)); r = sig * gain * np.sqrt(0.5 * (1 + pan))
    else:
        l, r = sig[0] * gain, sig[1] * gain
    a, b = max(i, 0), min(i + len(l), N)
    mixL[a:b] += l[a - i:b - i]; mixR[a:b] += r[a - i:b - i]


def tt(dur):
    return np.arange(int(dur * SR)) / SR


def band_noise(dur, lo, hi):
    n = rng.standard_normal(int(dur * SR))
    f = np.fft.rfft(n); fr = np.fft.rfftfreq(len(n), 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0
    out = np.fft.irfft(f, len(n))
    return out / (np.abs(out).max() + 1e-9)


def saw(freq, dur, nharm=None, phase=0.0):
    t = tt(dur)
    nh = nharm or max(1, int(5000 / freq))
    out = np.zeros_like(t)
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * k * freq * t + phase * k) / k
    return out * 0.55


def tri(freq, dur, nh=7):
    t = tt(dur); out = np.zeros_like(t)
    for j, k in enumerate(range(1, 2 * nh, 2)):
        out += ((-1) ** j) * np.sin(2 * np.pi * k * freq * t) / (k * k)
    return out * 0.8


# ---------------------------------------------------------------- instruments
def kick():
    t = tt(0.42)
    f = 45 + 95 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.16)
    click = band_noise(0.42, 1500, 6000) * np.exp(-t / 0.004) * 0.25
    return np.tanh(1.6 * (body + click)) * 0.9


def clap():
    t = tt(0.3)
    n = band_noise(0.3, 900, 4500)
    env = np.exp(-t / 0.09)
    for d in (0.0, 0.011, 0.022):  # flam
        env = env + 0.6 * np.exp(-np.clip(t - d, 0, None) / 0.006) * (t >= d)
    return n * env * 0.32


def hat(open_=False):
    d = 0.22 if open_ else 0.06
    t = tt(d)
    return band_noise(d, 7000, 16000) * np.exp(-t / (0.07 if open_ else 0.018)) * 0.22


def pluck(midi, dur=0.32):
    t = tt(dur)
    return tri(hz(midi), dur) * np.exp(-t / 0.11) * (1 - np.exp(-t / 0.002)) * 0.2


def bass_note(midi, dur):
    t = tt(dur)
    s = saw(hz(midi), dur, nharm=7) + 0.6 * np.sin(2 * np.pi * hz(midi) * t)
    env = (1 - np.exp(-t / 0.004)) * np.exp(-t / 0.35)
    env[-240:] *= np.linspace(1, 0, 240)
    return np.tanh(1.4 * s * env) * 0.32


def pad_bar(notes, bright):
    """One bar of a detuned saw chord, stereo. bright = harmonics ceiling in Hz."""
    dur = BAR + 0.05
    L = np.zeros(int(dur * SR)); R = np.zeros_like(L)
    for m in notes:
        f = hz(m)
        nh = max(1, int(bright / f))
        L += saw(f * 0.9965, dur, nh, phase=0.3) + 0.5 * saw(f * 1.004, dur, nh, phase=1.1)
        R += saw(f * 1.0035, dur, nh, phase=0.7) + 0.5 * saw(f * 0.996, dur, nh, phase=2.0)
    t = tt(dur)
    env = np.minimum(1, t / 0.03) * np.minimum(1, (dur - t) / 0.05)
    return np.vstack([L, R]) * env * 0.05


# Am  F  C  G   (voicings around middle C, roots for bass)
CHORDS = [([57, 60, 64, 69], 45), ([57, 60, 65, 69], 41), ([55, 60, 64, 67], 48), ([55, 59, 62, 67], 43)]
ARP = [0, 2, 1, 3, 2, 1, 3, 2]  # index into chord tones (+12) per 16th, repeated

PADS = {(k, b): pad_bar(CHORDS[k][0], b) for k in range(4) for b in (900, 3200)}
K, C, HC, HO = kick(), clap(), hat(), hat(True)


def pump(t_in_beat):
    return 0.4 + 0.6 * (1 - np.exp(-t_in_beat / 0.11))


# ---------------------------------------------------------------- arrangement
# Bar grid is locked so a downbeat lands exactly on the drop (title card).
first_bar = int(np.floor(-DROP / BAR))
last_bar = int(np.ceil((TOTAL - DROP) / BAR))
for b in range(first_bar, last_bar):
    t0 = DROP + b * BAR
    chord, root = CHORDS[b % 4]
    section = "intro" if t0 < DROP - 0.01 else ("end" if t0 >= END - 0.01 else ("closer" if t0 >= CLOSER - BAR * 0.5 else "main"))
    if section == "end":
        continue
    intro, closer = section == "intro", section == "closer"
    groove_b = b  # bars since drop

    # pad (filtered in intro, open otherwise), with sidechain pump when drums play
    p = PADS[(b % 4, 900 if (intro or closer) else 3200)].copy()
    if not intro:
        tp = tt(p.shape[1] / SR) % BEAT
        p = p * pump(tp)
    place(p, t0, gain=0.85 if not closer else 0.75)

    for beat in range(4):
        tb = t0 + beat * BEAT
        # hats on offbeats everywhere, 16ths in main section
        place(HC, tb + BEAT / 2, pan=0.25, gain=0.7 if intro else 1.0)
        if section == "main":
            place(HC, tb + BEAT / 4, pan=-0.2, gain=0.35)
            place(HC, tb + 3 * BEAT / 4, pan=-0.2, gain=0.35)
            place(K, tb)
            if beat in (1, 3):
                place(C, tb, gain=1.0)
        if closer and beat in (0, 2):
            place(K, tb, gain=0.55)
        # bass: offbeat 8ths, root, octave pop on beat 4
        if not intro:
            m = root + (12 if beat == 3 else 0)
            place(bass_note(m, BEAT * 0.45), tb + BEAT / 2, gain=0.8 if closer else 1.0)
            if beat == 0:
                place(bass_note(root, BEAT * 0.4), tb, gain=0.7 if closer else 0.9)
    # pluck arp enters 4 bars after the drop
    if section == "main" and groove_b >= 4 or closer:
        for s in range(16):
            m = chord[ARP[s % 8]] + 12
            place(pluck(m), t0 + s * BEAT / 4, pan=(-0.35 if s % 2 else 0.35), gain=0.8 if closer else 1.0)
    # open hat to lift each 8-bar phrase end
    if section == "main" and b % 8 == 7:
        place(HO, t0 + 3.5 * BEAT, pan=0.3)

# riser into the drop
rd = min(3.0, DROP)
t = tt(rd)
riser = band_noise(rd, 2500, 12000) * (t / rd) ** 2.2 * 0.22
place(riser, DROP - rd)
# drop impact
boom_t = tt(1.4)
boom = np.sin(2 * np.pi * np.cumsum(38 + 60 * np.exp(-boom_t / 0.05)) / SR) * np.exp(-boom_t / 0.45) * 0.7
place(boom, DROP); place(C, DROP, gain=0.8); place(HO, DROP, gain=1.2)

# ending: final chord + boom on the end card, ringing out
place(boom, END); place(K, END)
ring = PADS[(0, 3200)]
rt = tt(ring.shape[1] / SR)
for k in range(2):  # two bars of the tonic, fading
    place(ring * np.exp(-(rt + k * BAR) / 1.2), END + k * BAR, gain=0.9)
for s in range(8):
    place(pluck(CHORDS[0][0][ARP[s]] + 12, 0.5), END + s * BEAT / 2, pan=(-0.35 if s % 2 else 0.35), gain=0.9 * (1 - s / 9))

# ---------------------------------------------------------------- master
out = np.vstack([mixL, mixR])
fade = int(1.2 * SR)
out[:, -fade:] *= np.linspace(1, 0, fade) ** 1.5
out[:, :int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))
out = np.tanh(out * 1.1) / np.tanh(1.1)
out /= np.abs(out).max() / 0.89
pcm = (out.T * 32767).astype("<i2")
os.makedirs(os.path.join(ROOT, "music_sfx"), exist_ok=True)
dst = os.path.join(ROOT, "music_sfx/wrapped_bed.wav")
with wave.open(dst, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print("wrote %s  (%.2fs, drop at %.2fs, closer at %.2fs, end card at %.2fs)" % (dst, N / SR, DROP, CLOSER, END))
