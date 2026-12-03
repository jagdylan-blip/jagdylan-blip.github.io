#!/usr/bin/env python3
"""Build the Spotify Wrapped social edit.

  edl.json + footage/proxies + transcripts  ->  project/assets/aroll.mp4  (cut, reframed, audio-normalized)
                                             ->  project/index.html        (HyperFrames captions + graphics)

Usage:  .venv/bin/python scripts/build_edit.py [--html-only]
"""
import hashlib, html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FF = os.path.join(ROOT, ".venv/bin/ffmpeg")
BUILD = os.path.join(ROOT, "project/build")
ASSETS = os.path.join(ROOT, "project/assets")
W, H, FPS = 1080, 1920, 30

edl = json.load(open(os.path.join(ROOT, "edl.json")))
os.makedirs(BUILD, exist_ok=True)


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        sys.exit("ffmpeg failed:\n" + " ".join(args) + "\n" + r.stderr[-2000:])


# ---------------------------------------------------------------- video segments
def seg_file(i, s):
    key = json.dumps({k: s.get(k) for k in ("c", "in", "out", "zoom", "stabilize", "mute")}, sort_keys=True)
    return os.path.join(BUILD, "seg%02d_%s.mp4" % (i, hashlib.md5(key.encode()).hexdigest()[:8]))


def render_segment(i, s):
    out = seg_file(i, s)
    if os.path.exists(out):
        return out
    src = os.path.join(ROOT, "footage/proxies", edl["clips"][s["c"]] + ".mp4")
    dur = s["out"] - s["in"]
    vf = []
    if s.get("stabilize"):
        vf.append("deshake=rx=48:ry=48:edge=mirror")
    z, cx, cy = s.get("zoom", [1.0, 0.5, 0.5])
    if z > 1.0:
        cw, ch = int(W / z) // 2 * 2, int(H / z) // 2 * 2
        x = max(0, min(W - cw, int(cx * W - cw / 2)))
        y = max(0, min(H - ch, int(cy * H - ch / 2)))
        vf.append("crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (cw, ch, x, y, W, H))
    vf += ["setsar=1", "fps=%d" % FPS, "format=yuv420p"]
    af = "aresample=48000,aformat=channel_layouts=stereo,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.04" % (dur - 0.04)
    if s.get("mute"):
        af += ",volume=0.15"
    run([FF, "-v", "error", "-y", "-ss", str(s["in"]), "-i", src, "-t", "%.3f" % dur,
         "-vf", ",".join(vf), "-af", af, "-c:v", "libx264", "-preset", "fast", "-crf", "17",
         "-c:a", "pcm_s16le", "-f", "mov", out])
    return out


def make_sfx():
    whoosh = os.path.join(BUILD, "whoosh.wav")
    pop = os.path.join(BUILD, "pop.wav")
    if not os.path.exists(whoosh):
        run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.5:c=pink:a=0.6:r=48000",
             "-af", "highpass=f=500,lowpass=f=7000,afade=t=in:d=0.22:curve=exp,afade=t=out:st=0.22:d=0.28,volume=-10dB,aformat=channel_layouts=stereo",
             whoosh])
    if not os.path.exists(pop):
        run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "sine=f=900:d=0.09:r=48000",
             "-af", "afade=t=out:st=0.01:d=0.08,volume=-18dB,aformat=channel_layouts=stereo", pop])
    return whoosh, pop


# ---------------------------------------------------------------- captions
FILLERS = {"uh", "um", "Um", "Uh"}


def clean_words(clip, t0, t1, cap=True):
    data = json.load(open(os.path.join(ROOT, "transcripts", edl["clips"][clip] + ".json")))
    words = [w for seg in data["segments"] for w in seg.get("words", [])
             if w["start"] >= t0 - 0.05 and w["end"] <= t1 + 0.15]
    out = []
    for w in words:
        tok = w["word"].strip()
        if not tok:
            continue
        core = re.sub(r"[^\w']", "", tok)
        if core in FILLERS:
            continue
        if out and (tok[0] in ".,%'" or (tok == "000" and out[-1]["t"].isdigit())):
            out[-1]["t"] += ("," + tok) if tok == "000" else tok
            out[-1]["e"] = w["end"]
            continue
        m = re.match(r"^([\w']+)(.*)$", tok)
        if m and m.group(1) in edl["fixes"]:
            tok = edl["fixes"][m.group(1)] + m.group(2)
        out.append({"t": tok, "s": w["start"], "e": w["end"]})
    if out and cap:
        out[0]["t"] = out[0]["t"][0].upper() + out[0]["t"][1:]
    return out


def group_words(words):
    groups, cur = [], []
    for w in words:
        if cur and (len(cur) >= 3 or w["s"] - cur[-1]["e"] > 0.4 or
                    len(" ".join(x["t"] for x in cur + [w])) > 18):
            groups.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.?!,]$", w["t"]) and len(w["t"]) > 2:
            groups.append(cur); cur = []
    if cur:
        groups.append(cur)
    return groups


# ---------------------------------------------------------------- timeline
segments = edl["segments"]
timeline, captions, overlays, chapters, sfx = [], [], [], [], []
t = 0.0
for i, s in enumerate(segments):
    dur = s["out"] - s["in"]
    off = t - s["in"]  # source time -> output time
    timeline.append({"i": i, "start": t, "dur": dur})
    if s.get("chapter"):
        chapters.append({"at": t, "num": s["chapter"][0], "name": s["chapter"][1]})
        sfx.append(("whoosh", max(0, t - 0.15)))
    if s.get("title"):
        overlays.append({"type": "title", "at": t, "dur": dur})
        sfx.append(("whoosh", max(0, t - 0.15)))
    if s.get("endcard"):
        overlays.append({"type": "end", "at": t, "dur": dur})
        sfx.append(("whoosh", max(0, t - 0.15)))
    if s.get("section") == "closer":
        chapters.append({"at": t, "num": "", "name": ""})
    if not s.get("mute"):
        prev = segments[i - 1] if i else None
        cont = bool(prev and prev["c"] == s["c"] and abs(prev["out"] - s["in"]) < 1.0)
        for g in group_words(clean_words(s["c"], s["in"], s["out"], cap=not cont)):
            captions.append([{"t": w["t"], "s": round(max(w["s"] + off, t), 3), "e": round(min(w["e"] + off, t + dur), 3)} for w in g])
    for o in s.get("overlays", []):
        o = dict(o); o["at"] = round(o["at"] + off, 3); o["segEnd"] = round(t + dur, 3)
        overlays.append(o)
        if o["type"] in ("stat", "age", "count"):
            sfx.append(("pop", o["at"]))
    t += dur
TOTAL = round(t, 3)


# ---------------------------------------------------------------- a-roll assembly
def build_aroll():
    files = [render_segment(i, s) for i, s in enumerate(segments)]
    whoosh, pop = make_sfx()
    args = [FF, "-v", "error", "-y"]
    for f in files:
        args += ["-i", f]
    args += ["-i", whoosh, "-i", pop]
    n = len(files)
    fc = "".join("[%d:v][%d:a]" % (k, k) for k in range(n)) + "concat=n=%d:v=1:a=1[v][dlg];" % n
    fc += "[dlg]dynaudnorm=f=200:g=11:m=6:p=0.9[dn];"
    mix = ["[dn]"]
    wk = [x for x in sfx if x[0] == "whoosh"]; pk = [x for x in sfx if x[0] == "pop"]
    if wk:
        fc += "[%d:a]asplit=%d%s;" % (n, len(wk), "".join("[w%d]" % k for k in range(len(wk))))
    if pk:
        fc += "[%d:a]asplit=%d%s;" % (n + 1, len(pk), "".join("[p%d]" % k for k in range(len(pk))))
    for k, (_, at) in enumerate(wk):
        d = int(at * 1000); fc += "[w%d]adelay=%d|%d[wd%d];" % (k, d, d, k); mix.append("[wd%d]" % k)
    for k, (_, at) in enumerate(pk):
        d = int(at * 1000); fc += "[p%d]adelay=%d|%d[pd%d];" % (k, d, d, k); mix.append("[pd%d]" % k)
    fc += "".join(mix) + "amix=inputs=%d:normalize=0:duration=first[mx];" % len(mix)
    fc += "[mx]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
    os.makedirs(ASSETS, exist_ok=True)
    out = os.path.join(ASSETS, "aroll.mp4")
    run(args + ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium",
                "-crf", "17", "-g", "15", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    print("aroll.mp4: %.2fs, %d segments" % (TOTAL, n))


# ---------------------------------------------------------------- HyperFrames composition
def esc(x):
    return html.escape(str(x))


def build_html():
    els, js = [], []
    uid = [0]

    def nid(p):
        uid[0] += 1
        return "%s%d" % (p, uid[0])

    # captions
    for gi, g in enumerate(captions):
        start = g[0]["s"]
        nxt = captions[gi + 1][0]["s"] if gi + 1 < len(captions) else TOTAL
        end = min(nxt, g[-1]["e"] + 0.6)
        end = max(end, start + 0.35)
        cid = nid("cap")
        spans = []
        for w in g:
            wid = nid("w")
            w = dict(w); w["t"] = re.sub(r"(?<=[\w%]{2})[.,]$", "", w["t"])
            spans.append('<span class="w"><span class="t">%s</span><span class="t on" id="%s">%s</span></span>' % (esc(w["t"]), wid, esc(w["t"])))
            js.append('tl.set("#%s",{opacity:1},%.3f);' % (wid, w["s"] - start + start))
            js.append('tl.set("#%s",{opacity:0},%.3f);' % (wid, max(w["e"], w["s"] + 0.12) + 0.0))
        els.append('<div id="%s" class="clip cap" data-start="%.3f" data-duration="%.3f"><div class="capin">%s</div></div>'
                   % (cid, start, end - start, " ".join(spans)))
        js.append('tl.fromTo("#%s .capin",{scale:0.86,y:18},{scale:1,y:0,duration:0.16,ease:"back.out(2.5)"},%.3f);' % (cid, start))

    # chapter cards + persistent tags
    real = [c for c in chapters]
    for k, c in enumerate(real):
        if not c["name"]:
            continue
        nxt = real[k + 1]["at"] if k + 1 < len(real) else TOTAL
        cid, tid = nid("ch"), nid("tag")
        els.append('<div id="%s" class="clip chapter" data-start="%.3f" data-duration="1.0"><div class="chbg"></div>'
                   '<div class="chnum">%s</div><div class="chname">%s</div></div>' % (cid, c["at"] - 0.05, esc(c["num"]), esc(c["name"])))
        a = c["at"] - 0.05
        js.append('tl.fromTo("#%s .chbg",{yPercent:100},{yPercent:0,duration:0.22,ease:"power3.out"},%.3f);' % (cid, a))
        js.append('tl.fromTo("#%s .chnum",{y:120,opacity:0},{y:0,opacity:1,duration:0.25,ease:"back.out(1.8)"},%.3f);' % (cid, a + 0.08))
        js.append('tl.fromTo("#%s .chname",{y:160,opacity:0},{y:0,opacity:1,duration:0.28,ease:"back.out(1.6)"},%.3f);' % (cid, a + 0.12))
        js.append('tl.to("#%s",{yPercent:-100,duration:0.2,ease:"power3.in"},%.3f);' % (cid, a + 0.8))
        els.append('<div id="%s" class="clip tag" data-start="%.3f" data-duration="%.3f"><span class="tagnum">%s</span>%s</div>'
                   % (tid, a + 0.85, nxt - (a + 0.85), esc(c["num"]), esc(c["name"])))
        js.append('tl.fromTo("#%s",{x:-260,opacity:0},{x:0,opacity:1,duration:0.3,ease:"back.out(1.7)"},%.3f);' % (tid, a + 0.85))

    for o in overlays:
        typ = o["type"]
        if typ == "title":
            oid = nid("title")
            els.append('<div id="%s" class="clip titlecard" data-start="%.3f" data-duration="%.3f"><div class="tbg"></div>'
                       '<div class="blob b1"></div><div class="blob b2"></div>'
                       '<div class="tk">SPOTIFY WRAPPED</div><div class="tyear">2026</div><div class="tsub">we asked around<br>campus at UNL</div></div>'
                       % (oid, o["at"] - 0.05, o["dur"] + 0.05))
            a = o["at"] - 0.05
            js.append('tl.fromTo("#%s .tbg",{scale:1.25,opacity:0},{scale:1,opacity:1,duration:0.25,ease:"power2.out"},%.3f);' % (oid, a))
            js.append('tl.fromTo("#%s .b1",{scale:0,rotation:-40},{scale:1,rotation:0,duration:0.6,ease:"elastic.out(1,0.6)"},%.3f);' % (oid, a + 0.05))
            js.append('tl.fromTo("#%s .b2",{scale:0,rotation:30},{scale:1,rotation:0,duration:0.6,ease:"elastic.out(1,0.6)"},%.3f);' % (oid, a + 0.15))
            js.append('tl.to("#%s .b1",{rotation:25,x:40,duration:%.2f,ease:"none"},%.3f);' % (oid, o["dur"] - 0.6, a + 0.65))
            js.append('tl.fromTo("#%s .tk",{y:-80,opacity:0},{y:0,opacity:1,duration:0.3,ease:"back.out(2)"},%.3f);' % (oid, a + 0.1))
            js.append('tl.fromTo("#%s .tyear",{scale:2.4,opacity:0},{scale:1,opacity:1,duration:0.35,ease:"expo.out"},%.3f);' % (oid, a + 0.2))
            js.append('tl.fromTo("#%s .tsub",{y:80,opacity:0},{y:0,opacity:1,duration:0.3,ease:"back.out(2)"},%.3f);' % (oid, a + 0.45))
            js.append('tl.to("#%s",{opacity:0,scale:1.08,duration:0.15},%.3f);' % (oid, a + o["dur"] - 0.1))
        elif typ == "end":
            oid = nid("end")
            els.append('<div id="%s" class="clip endcard" data-start="%.3f" data-duration="%.3f"><div class="tbg"></div>'
                       '<div class="blob b1"></div><div class="blob b2"></div>'
                       '<div class="eq">what was<br><span>YOUR</span><br>top artist?</div><div class="ecta">drop it below ↓</div></div>'
                       % (oid, o["at"] - 0.05, o["dur"] + 0.05))
            a = o["at"] - 0.05
            js.append('tl.fromTo("#%s .tbg",{yPercent:100},{yPercent:0,duration:0.25,ease:"power3.out"},%.3f);' % (oid, a))
            js.append('tl.fromTo("#%s .b1",{scale:0},{scale:1,duration:0.6,ease:"elastic.out(1,0.6)"},%.3f);' % (oid, a + 0.1))
            js.append('tl.fromTo("#%s .b2",{scale:0},{scale:1,duration:0.6,ease:"elastic.out(1,0.6)"},%.3f);' % (oid, a + 0.2))
            js.append('tl.fromTo("#%s .eq",{scale:0.6,opacity:0},{scale:1,opacity:1,duration:0.4,ease:"back.out(2)"},%.3f);' % (oid, a + 0.2))
            js.append('tl.fromTo("#%s .ecta",{y:60,opacity:0},{y:0,opacity:1,duration:0.3,ease:"back.out(2)"},%.3f);' % (oid, a + 0.6))
            js.append('tl.to("#%s .ecta",{y:14,duration:0.35,ease:"sine.inOut",repeat:3,yoyo:true},%.3f);' % (oid, a + 1.0))
        elif typ == "lower":
            oid = nid("low")
            dur = min(2.6, o["segEnd"] - o["at"])
            sub = '<div class="lsub">%s</div>' % esc(o["sub"]) if o.get("sub") else ""
            els.append('<div id="%s" class="clip lower" data-start="%.3f" data-duration="%.3f"><div class="lname">%s</div>%s</div>'
                       % (oid, o["at"], dur, esc(o["name"]), sub))
            js.append('tl.fromTo("#%s",{x:-500},{x:0,duration:0.35,ease:"back.out(1.4)"},%.3f);' % (oid, o["at"]))
            js.append('tl.to("#%s",{x:-560,duration:0.25,ease:"power2.in"},%.3f);' % (oid, o["at"] + dur - 0.25))
        elif typ == "stat":
            oid = nid("stat")
            dur = min(2.4, o["segEnd"] - o["at"])
            els.append('<div id="%s" class="clip stat" data-start="%.3f" data-duration="%.3f"><div class="sbig">%s</div><div class="ssmall">%s</div></div>'
                       % (oid, o["at"], dur, esc(o["big"]), esc(o["small"])))
            js.append('tl.fromTo("#%s",{scale:0,rotation:-14},{scale:1,rotation:-4,duration:0.4,ease:"back.out(2.2)"},%.3f);' % (oid, o["at"]))
            js.append('tl.to("#%s",{rotation:-2,y:-10,duration:%.2f,ease:"sine.inOut"},%.3f);' % (oid, dur - 0.6, o["at"] + 0.4))
            js.append('tl.to("#%s",{scale:0,opacity:0,duration:0.18,ease:"power2.in"},%.3f);' % (oid, o["at"] + dur - 0.18))
        elif typ == "age":
            oid = nid("age")
            dur = min(2.6, o["segEnd"] - o["at"])
            els.append('<div id="%s" class="clip age" data-start="%.3f" data-duration="%.3f"><div class="agel">listening age</div><div class="agev">%s</div></div>'
                       % (oid, o["at"], dur, esc(o["value"])))
            js.append('tl.fromTo("#%s",{scale:0,rotation:40},{scale:1,rotation:8,duration:0.5,ease:"elastic.out(1,0.55)"},%.3f);' % (oid, o["at"]))
            js.append('tl.to("#%s",{scale:0,duration:0.18,ease:"power2.in"},%.3f);' % (oid, o["at"] + dur - 0.18))
        elif typ == "count":
            oid = nid("cnt")
            dur = min(2.8, o["segEnd"] - o["at"])
            steps, roll = 14, 0.9
            vals = []
            for k in range(steps + 1):
                p = k / steps
                vals.append(int(round(o["value"] * (1 - (1 - p) ** 3))))
            inner = []
            for k, v in enumerate(vals):
                st = o["at"] + roll * k / steps
                d = (roll / steps) if k < steps else (dur - roll)
                inner.append('<div class="clip cval" data-start="%.3f" data-duration="%.3f">%s</div>' % (st, d, "{:,}".format(v)))
            els.append('<div id="%s" class="clip count" data-start="%.3f" data-duration="%.3f"><div class="cnum">%s</div><div class="csmall">%s</div></div>'
                       % (oid, o["at"], dur, "".join(inner), esc(o["small"])))
            js.append('tl.fromTo("#%s",{scale:0.3,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"back.out(2)"},%.3f);' % (oid, o["at"]))
            js.append('tl.fromTo("#%s .cnum",{scale:1},{scale:1.12,duration:0.12,yoyo:true,repeat:1,ease:"power2.out"},%.3f);' % (oid, o["at"] + roll))
            js.append('tl.to("#%s",{scale:0,opacity:0,duration:0.18,ease:"power2.in"},%.3f);' % (oid, o["at"] + dur - 0.18))

    tpl = open(os.path.join(ROOT, "scripts/composition_template.html")).read()
    page = (tpl.replace("__TOTAL__", "%.3f" % TOTAL)
               .replace("__ELEMENTS__", "\n      ".join(els))
               .replace("__TIMELINE__", "\n      ".join(js)))
    open(os.path.join(ROOT, "project/index.html"), "w").write(page)
    json.dump({"total": TOTAL, "timeline": timeline, "captions": captions, "overlays": overlays, "chapters": chapters},
              open(os.path.join(BUILD, "timeline.json"), "w"), indent=1, ensure_ascii=False)
    # SRT for platform upload
    def ts(x):
        ms = int(round(x * 1000)); return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)
    with open(os.path.join(ROOT, "exports/captions.srt"), "w") as f:
        for k, g in enumerate(captions, 1):
            f.write("%d\n%s --> %s\n%s\n\n" % (k, ts(g[0]["s"]), ts(g[-1]["e"]), " ".join(w["t"] for w in g)))
    print("index.html: %d caption groups, %d overlays, total %.2fs" % (len(captions), len(overlays), TOTAL))


if __name__ == "__main__":
    if "--html-only" not in sys.argv:
        build_aroll()
    build_html()
