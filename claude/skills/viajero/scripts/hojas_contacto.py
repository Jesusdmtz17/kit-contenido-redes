"""Hojas de contacto: una imagen por clip con fotogramas muestreados y su marca de tiempo, para "ver" el material.

Uso: python -I hojas_contacto.py <clip_o_carpeta> --out <carpeta_hojas> [--cada 3] [--max 12]
Sin --cada, reparte --max fotogramas a lo largo del clip.
"""
import argparse
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_VIDEO, duracion, ejecutar, herramienta, listar, ruta_filtro  # noqa: E402

FUENTE = Path("C:/Windows/Fonts/arial.ttf")


def generar_hoja(clip: Path, destino: Path, cada: float | None, maximo: int) -> list:
    dur = duracion(clip)
    intervalo = cada or max(dur / maximo, 0.5)
    total = max(1, min(math.ceil(dur / intervalo), 60))
    columnas = 4 if total > 6 else min(total, 3)
    filas = math.ceil(min(total, maximo) / columnas)
    sello = (f"drawtext=fontfile='{ruta_filtro(FUENTE)}':text='%{{pts\\:hms}}':x=8:y=8:fontsize=22:"
             f"fontcolor=white:box=1:boxcolor=black@0.6")
    filtro = f"fps=1/{intervalo:.3f},scale=-2:320,{sello},tile={columnas}x{filas}:padding=4:color=black"
    destino.mkdir(parents=True, exist_ok=True)
    patron = destino / f"{clip.stem}_%02d.jpg"
    ejecutar([herramienta("ffmpeg"), "-v", "error", "-y", "-i", str(clip), "-vf", filtro, "-q:v", "4", str(patron)])
    return sorted(destino.glob(f"{clip.stem}_*.jpg"))


def hoja_combinada(clips: list, destino: Path, por_clip: int = 4, alto: int = 150, por_imagen: int = 10) -> list:
    """Vista general barata en tokens: una fila de fotogramas por clip, varios clips por imagen."""
    from PIL import Image, ImageDraw, ImageFont

    fuente = ImageFont.truetype(str(FUENTE), 16)
    filas = []
    for clip in clips:
        dur = duracion(clip)
        filtro = f"fps={por_clip}/{max(dur, 0.1):.3f},scale=-2:{alto},tile={por_clip}x1:padding=2"
        tmp = destino / f"_fila_{clip.stem}.png"
        ejecutar([herramienta("ffmpeg"), "-v", "error", "-y", "-i", str(clip), "-vf", filtro, "-frames:v", "1", str(tmp)])
        filas.append((f"{clip.name} ({dur:.0f} s)", Image.open(tmp).convert("RGB")))
        tmp.unlink(missing_ok=True)
    salidas = []
    for n in range(0, len(filas), por_imagen):
        grupo = filas[n:n + por_imagen]
        ancho = max(img.width for _, img in grupo)
        lienzo = Image.new("RGB", (ancho, sum(img.height + 22 for _, img in grupo)), "black")
        dibujo, y = ImageDraw.Draw(lienzo), 0
        for etiqueta, img in grupo:
            dibujo.text((4, y + 2), etiqueta, fill="white", font=fuente)
            lienzo.paste(img, (0, y + 22))
            y += img.height + 22
        ruta = destino / f"resumen_{n // por_imagen + 1:02d}.jpg"
        lienzo.save(ruta, quality=80)
        salidas.append(ruta)
    return salidas


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--cada", type=float, help="segundos entre fotogramas")
    parser.add_argument("--max", type=int, default=12, help="fotogramas por hoja")
    parser.add_argument("--resumen", action="store_true",
                        help="una sola imagen con 4 fotogramas por clip (hasta 10 clips por imagen)")
    args = parser.parse_args()

    if args.resumen:
        args.out.mkdir(parents=True, exist_ok=True)
        try:
            for ruta in hoja_combinada(listar(args.entrada, EXT_VIDEO), args.out):
                print(f"Resumen: {ruta}")
        except RuntimeError as error:
            print(f"ERROR {error}")
        return

    for clip in listar(args.entrada, EXT_VIDEO):
        try:
            hojas = generar_hoja(clip, args.out, args.cada, args.max)
            print(f"{clip.name}: {', '.join(h.name for h in hojas)}")
        except RuntimeError as error:
            print(f"{clip.name}: ERROR {error}")


if __name__ == "__main__":
    main()
