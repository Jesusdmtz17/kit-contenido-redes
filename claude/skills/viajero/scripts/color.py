"""Igualar color entre cámaras: medir clips, proponer corrección hacia un clip de referencia y comparar antes/después.

Uso:
  python -I color.py medir <carpeta_clips> --out color.json
  python -I color.py corregir color.json --ref <archivo_referencia>     (escribe los filtros dentro de color.json)
  python -I color.py comparar color.json --carpeta <carpeta_clips> --out comparacion.jpg
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_VIDEO, duracion, guardar_json, herramienta, listar  # noqa: E402

MUESTRAS = 8
ANCHO, ALTO = 96, 170
FUENTE = "C:/Windows/Fonts/arial.ttf"


def fotograma_rgb(clip: Path, segundo: float, filtro: str = "", ancho: int = ANCHO, alto: int = ALTO) -> np.ndarray:
    cadena = f"{filtro + ',' if filtro else ''}scale={ancho}:{alto}"
    cmd = [herramienta("ffmpeg"), "-v", "error", "-ss", f"{segundo:.2f}", "-i", str(clip), "-frames:v", "1",
           "-vf", cadena, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    datos = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(datos, dtype=np.uint8).reshape(alto, ancho, 3).astype(np.float32)


def medir_clip(clip: Path) -> dict:
    dur = duracion(clip)
    cuadros = [fotograma_rgb(clip, dur * (i + 0.5) / MUESTRAS) for i in range(MUESTRAS)]
    pixeles = np.concatenate([c.reshape(-1, 3) for c in cuadros])
    luma = pixeles @ np.array([0.2126, 0.7152, 0.0722])
    maximo, minimo = pixeles.max(axis=1), pixeles.min(axis=1)
    saturacion = np.where(maximo > 0, (maximo - minimo) / np.maximum(maximo, 1), 0)
    r, g, b = pixeles.mean(axis=0)
    return {"luma": round(float(luma.mean()), 2), "contraste": round(float(luma.std()), 2),
            "saturacion": round(float(saturacion.mean()), 4), "r": round(float(r), 2),
            "g": round(float(g), 2), "b": round(float(b), 2)}


def limitar(valor: float, minimo: float, maximo: float) -> float:
    return round(max(minimo, min(maximo, valor)), 3)


def filtro_hacia(clip: dict, ref: dict) -> str:
    """Corrección aproximada: el usuario la aprueba viendo la comparación."""
    contraste = limitar(ref["contraste"] / max(clip["contraste"], 1), 0.8, 1.25)
    brillo = limitar((ref["luma"] - clip["luma"]) / 255, -0.15, 0.15)
    saturacion = limitar(ref["saturacion"] / max(clip["saturacion"], 0.01), 0.7, 1.4)
    tinte = {c: limitar(((ref[c] - ref["luma"]) - (clip[c] - clip["luma"])) / 255 * 2, -0.3, 0.3) for c in "rgb"}
    return (f"eq=contrast={contraste}:brightness={brillo}:saturation={saturacion},"
            f"colorbalance=rm={tinte['r']}:gm={tinte['g']}:bm={tinte['b']}")


def comando_medir(args) -> None:
    resultado = {}
    for clip in listar(args.carpeta, EXT_VIDEO):
        try:
            resultado[clip.name] = medir_clip(clip)
            print(f"{clip.name}: {resultado[clip.name]}")
        except (subprocess.CalledProcessError, ValueError) as error:
            print(f"{clip.name}: ERROR {error}")
    guardar_json({"clips": resultado}, args.out)


def comando_corregir(args) -> None:
    datos = json.loads(args.json.read_text(encoding="utf-8"))
    if args.ref not in datos["clips"]:
        sys.exit(f"La referencia {args.ref} no está en {args.json}")
    ref = datos["clips"][args.ref]
    filtros = {nombre: ("" if nombre == args.ref else filtro_hacia(valores, ref))
               for nombre, valores in datos["clips"].items()}
    guardar_json({**datos, "referencia": args.ref, "filtros": filtros}, args.json)
    for nombre, filtro in filtros.items():
        print(f"{nombre}: {filtro or '(referencia)'}")


def comando_comparar(args) -> None:
    datos = json.loads(args.json.read_text(encoding="utf-8"))
    filtros = datos.get("filtros") or sys.exit("Primero ejecuta 'corregir'.")
    ancho, alto = 270, 480
    fuente = ImageFont.truetype(FUENTE, 18)
    lienzo = Image.new("RGB", (ancho * 2 + 12, (alto + 30) * len(filtros)), "black")
    dibujo = ImageDraw.Draw(lienzo)
    for fila, (nombre, filtro) in enumerate(filtros.items()):
        clip = args.carpeta / nombre
        medio = duracion(clip) / 2
        for col, f in enumerate(("", filtro)):
            cuadro = fotograma_rgb(clip, medio, f, ancho, alto).astype(np.uint8)
            lienzo.paste(Image.fromarray(cuadro), (col * (ancho + 12), fila * (alto + 30) + 30))
        etiqueta = f"{nombre}  |  antes / después" if filtro else f"{nombre}  |  REFERENCIA"
        dibujo.text((6, fila * (alto + 30) + 6), etiqueta, fill="white", font=fuente)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    lienzo.save(args.out, quality=88)
    print(f"Comparación guardada en {args.out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="accion", required=True)
    medir = sub.add_parser("medir")
    medir.add_argument("carpeta", type=Path)
    medir.add_argument("--out", type=Path, required=True)
    corregir = sub.add_parser("corregir")
    corregir.add_argument("json", type=Path)
    corregir.add_argument("--ref", required=True)
    comparar = sub.add_parser("comparar")
    comparar.add_argument("json", type=Path)
    comparar.add_argument("--carpeta", type=Path, required=True)
    comparar.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    {"medir": comando_medir, "corregir": comando_corregir, "comparar": comando_comparar}[args.accion](args)


if __name__ == "__main__":
    main()
