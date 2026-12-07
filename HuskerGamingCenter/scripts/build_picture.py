"""Cuts the picture to the voice track -> motion/assets/base.mp4 (no text; graphics are added in motion/index.html)."""
import subprocess, shutil, os
from pathlib import Path
from cuts import SEGS, FPS, TOTAL
TAIL = 30
B = lambda n, at, g="": ("broll", f"proxies/IMG_{n}.mp4", at, g)
LIFT = ",eq=gamma=1.15:saturation=1.05"
REC = "ScreenRecording_12-07-2026 16-23-36_1.MP4"
# (edited second it starts, what is shown). "split" = host below, graphic on top. "rec" = host below, website on top.
SHOTS = [
 (0,"host"),(1.80,B(7497,9,LIFT)),(3.70,"host"),(5.44,B(7501,4.6)),(9.47,B(7497,12.6,LIFT)),
 (11.9,"split"),(17.0,"host"),(19.9,B(7499,1,LIFT)),(23.2,B(7498,2,LIFT)),(25.13,"host"),
 (27.5,("rec",3.0,4.15)),(30.5,"host"),(32.1,B(7497,2,LIFT)),(34.8,B(7496,1,LIFT)),(37.25,"host"),
 (46.55,"split"),(53.1,"wyatt"),(60.3,B(7498,8,LIFT)),(62.7,"wyatt"),(63.9,"host"),
 (64.9,"split"),(69.0,B(7502,8)),(71.3,"host"),(73.8,"split"),(81.1,"host"),
 (83.8,("rec",11.45,12.1)),(88.2,"host"),(91.2,"split"),(96.2,"host"),(98.3,B(7497,15.4,LIFT)),(100.9,B(7502,12.6)),
]
starts = [s[2] for s in SEGS]
def snap(t):
    f = round(t*FPS); near = min(starts, key=lambda s: abs(s-f))
    return near if abs(near-f) <= 4 else f
shots = [(snap(t), k) for t, k in SHOTS] + [(TOTAL+TAIL, None)]
out = Path("build/pieces"); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
files = []
def render(inp, vf, n, complex=False):
    p = out/f"{len(files):03d}.mp4"; files.append(p)
    subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*inp,"-filter_complex" if complex else "-vf",vf,*(["-map","[v]"] if complex else []),
        "-an","-frames:v",str(n),"-r",str(FPS),"-c:v","libx264","-preset","fast","-crf","16","-pix_fmt","yuv420p",
        "-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",str(p)],check=True)
    got = int(subprocess.check_output(["ffprobe","-v","error","-count_packets","-select_streams","v","-show_entries","stream=nb_read_packets","-of","csv=p=0",str(p)]).decode().strip().strip(","))
    assert got == n, (p, got, n)
def source(f):
    return next((s, a+(f-st)/FPS) for s, a, st, n in SEGS if st <= f < st+n)
zoom = 0
for (f0, kind), (f1, _) in zip(shots, shots[1:]):
    if kind[0] == "broll":
        _, file, at, g = kind
        render(["-ss",str(at),"-i",file], f"fps={FPS},setsar=1{g}", f1-f0); continue
    cuts = sorted({f0, f1, *[s for s in starts if f0 < s < f1]})
    for a, b in zip(cuts, cuts[1:]):
        src, at = source(a); n = b-a
        if kind == "wyatt":
            assert src == "W"; render(["-ss",f"{at:.4f}","-i","proxies/IMG_7500.mp4"], "setsar=1", n); continue
        assert src == "H", (a, src)
        zoom ^= 1; inp = ["-ss",f"{at:.4f}","-i","build/host.mp4"]
        if kind == "host":
            z = 1.14 if zoom else 1.0; w, h = int(1440/z)//2*2, int(2560/z)//2*2
            render(inp, f"crop={w}:{h}:{int((1440-w)*.53)}:{int((2560-h)*.36)},scale=1080:1920,setsar=1", n)
        else:
            low = "crop=1440:1494:0:585,scale=1080:1120,setsar=1"
            if kind == "split":
                render(inp, low+",pad=1080:1920:0:800:color=0x161616", n)
            else:
                _, r0, r1 = kind; rate = (r1-r0)/((f1-f0)/FPS); rs = r0+(a-f0)/FPS*rate
                render(inp+["-ss",f"{rs:.3f}","-i",REC], f"[0:v]{low},pad=1080:1920:0:800[b];[1:v]setpts=(PTS-STARTPTS)/{rate},fps={FPS},crop=1180:874:0:627,scale=1080:800,setsar=1[r];[b][r]overlay=0:0[v]", n, True)
Path("build/list.txt").write_text("".join(f"file '{p.resolve()}'\n" for p in files))
os.makedirs("motion/assets", exist_ok=True)
subprocess.run(["ffmpeg","-nostdin","-v","error","-y","-f","concat","-safe","0","-i","build/list.txt","-c","copy","-movflags","+faststart","motion/assets/base.mp4"],check=True)
print("frames", TOTAL+TAIL, "longest shots:", sorted([(round((b[0]-a[0])/FPS,1), round(a[0]/FPS,1)) for a,b in zip(shots,shots[1:])])[-5:])
