"""Une los tramos de cortes.json en un mp4 (H.264, 25 fps)."""
import json, subprocess
from pathlib import Path
AQUI = Path(__file__).parent
FF = r"C:\Users\TEST\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg.Essentials_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-8.1.1-essentials_build\bin\ffmpeg.exe"
cortes = json.loads((AQUI / "cortes.json").read_text(encoding="utf-8"))
fuentes = sorted({c[0] for c in cortes}); ent = []
for f in fuentes: ent += ["-i", f]
fil, et = [], []
for i, (f, a, z) in enumerate(cortes):
    if z - a < 0.2: continue
    k = fuentes.index(f)
    fil.append(f"[{k}:v]trim=start={max(a,0):.3f}:end={z:.3f},setpts=PTS-STARTPTS,fps=25,scale=1280:800,setsar=1[v{i}]"); et.append(f"[v{i}]")
fil.append("".join(et) + f"concat=n={len(et)}:v=1:a=0[out]")
sal = AQUI / "recorrido_confinacasa.mp4"
subprocess.run([FF, "-y", *ent, "-filter_complex", ";".join(fil), "-map", "[out]", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(sal)], check=True)
print("listo:", sal)
