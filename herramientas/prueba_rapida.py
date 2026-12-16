"""Prueba de humo del kit: crea un proyecto temporal con material sintético y genera un borrador con montar_reel.py.

Uso: <KIT_HOME>\\venv\\Scripts\\python.exe -I herramientas\\prueba_rapida.py [--scripts <carpeta scripts>]
No necesita videos tuyos ni modelos de Whisper. Si termina con "PRUEBA OK", FFmpeg, Pillow y los scripts funcionan.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--scripts", type=Path, default=Path.home() / ".claude" / "skills" / "viajero" / "scripts")
args = parser.parse_args()
sys.path.insert(0, str(args.scripts))
from comun import herramienta  # noqa: E402

fuente = Path("C:/Windows/Fonts/arial.ttf")
if not fuente.exists():
    sys.exit("No encuentro una fuente de prueba (C:/Windows/Fonts/arial.ttf).")

ff = herramienta("ffmpeg")
with tempfile.TemporaryDirectory() as tmp:
    p = Path(tmp)
    for d in ("brutos", "audios", "trabajo", "salida", "marca/fuentes"):
        (p / d).mkdir(parents=True)
    run = lambda *a: subprocess.run([ff, "-v", "error", "-y", *a], check=True)  # noqa: E731
    run("-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=5", str(p / "brutos/a.mp4"))
    run("-f", "lavfi", "-i", "sine=f=220:d=6", str(p / "audios/voz.wav"))
    (p / "marca/fuentes/F.ttf").write_bytes(fuente.read_bytes())
    (p / "marca/identidad.json").write_text(json.dumps({
        "colores": {"principal": "#FFE373"},
        "fuentes": {"titulos": "marca/fuentes/F.ttf", "subtitulos": "marca/fuentes/F.ttf"}}), encoding="utf-8")
    palabras = [{"inicio": .2 + i * .4, "fin": .55 + i * .4, "palabra": w} for i, w in enumerate("Hola esto es una prueba del kit.".split())]
    (p / "trabajo/t.json").write_text(json.dumps({"segmentos": [{"palabras": palabras}]}), encoding="utf-8")
    (p / "trabajo/montaje.json").write_text(json.dumps({
        "segmentos": [{"archivo": "brutos/a.mp4", "inicio": 0.5, "duracion": 4}],
        "voces": [{"archivo": "audios/voz.wav", "inicio": 0, "transcripcion": "trabajo/t.json"}],
        "tarjetas": [{"texto": "Precio entrada", "inicio": 1, "fin": 3, "centro_y": 700}]}), encoding="utf-8")
    r = subprocess.run([sys.executable, "-I", str(args.scripts / "montar_reel.py"), str(p / "trabajo/montaje.json")],
                       capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-600:])
    ok = r.returncode == 0 and (p / "trabajo/borrador.mp4").stat().st_size > 10_000
    print("PRUEBA OK" if ok else "PRUEBA FALLO")
    sys.exit(0 if ok else 1)
