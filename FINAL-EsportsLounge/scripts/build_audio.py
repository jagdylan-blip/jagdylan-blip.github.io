import subprocess
from cuts import SEGS, FPS, TOTAL
ff = lambda *a: subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*a], check=True)
ff("-i","IMG_7518.MOV","-map","0:a:0","-af","highpass=f=80,loudnorm=I=-16:TP=-2:LRA=9","-ar","48000","-ac","1","build/H.wav")
ff("-i","IMG_7500.MOV","-map","0:a:0","-af","highpass=f=110,afftdn=nr=10:nf=-35,loudnorm=I=-16:TP=-2:LRA=9","-ar","48000","-ac","1","build/W.wav")
parts, names = [], []
for i,(s,a,f,n) in enumerate(SEGS):
    d = n/FPS
    parts.append(f"[{'HW'.index(s)}:a]atrim=start={a}:duration={d},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015}:d=0.015[a{i}]"); names.append(f"[a{i}]")
ff("-i","build/H.wav","-i","build/W.wav","-filter_complex",";".join(parts)+";"+"".join(names)+f"concat=n={len(SEGS)}:v=0:a=1,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-14:TP=-1.5:LRA=8[o]","-map","[o]","-ar","48000","-ac","2","build/voice.wav")
print("seconds", TOTAL/FPS)
