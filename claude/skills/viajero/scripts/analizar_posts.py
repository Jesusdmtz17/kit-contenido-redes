"""Analiza videos publicados del propio usuario: transcripción, hoja de contacto, caption y métricas (info.json de
yt-dlp si existe). Genera una ficha por post y un índice para seguir la evolución del estilo del perfil.

Uso: python -I analizar_posts.py <carpeta_videos> --out <carpeta_salida> [--modelo small]
Descarga previa sugerida (solo videos propios):
  yt-dlp --write-info-json -o "%(upload_date)s_%(id)s.%(ext)s" <url>
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_VIDEO, guardar_json, listar  # noqa: E402
from hojas_contacto import generar_hoja  # noqa: E402
from transcribir import guardar, transcribir  # noqa: E402

CAMPOS = ("upload_date", "duration", "view_count", "like_count", "comment_count", "repost_count", "webpage_url")


def leer_info(video: Path) -> dict:
    info = video.with_suffix(".info.json")
    if not info.exists():
        return {}
    datos = json.loads(info.read_text(encoding="utf-8"))
    return {"caption": datos.get("description") or datos.get("title", ""),
            **{c: datos.get(c) for c in CAMPOS}}


def ficha(video: Path, info: dict, transcripcion: dict, hojas: list) -> str:
    texto = " ".join(s["texto"] for s in transcripcion["segmentos"])
    primeras = " ".join(p["palabra"] for s in transcripcion["segmentos"] for p in s["palabras"])[:160]
    metricas = ", ".join(f"{c}: {info[c]}" for c in CAMPOS if info.get(c) is not None)
    return (f"# {video.name}\n\n- Métricas: {metricas or 'sin info.json'}\n"
            f"- Hojas de contacto: {', '.join(h.name for h in hojas)}\n"
            f"- Primeras palabras (hook hablado): {primeras}\n\n"
            f"## Caption\n{info.get('caption') or '(no disponible)'}\n\n## Transcripción\n{texto}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--modelo", default="small")
    args = parser.parse_args()

    indice = []
    for video in listar(args.carpeta, EXT_VIDEO):
        destino = args.out / video.stem
        try:
            transcripcion = transcribir(video, args.modelo)
            guardar(transcripcion, destino, "transcripcion")
            hojas = generar_hoja(video, destino, None, 12)
        except (RuntimeError, ValueError) as error:
            print(f"{video.name}: ERROR {error}")
            continue
        info = leer_info(video)
        (destino / "ficha.md").write_text(ficha(video, info, transcripcion, hojas), encoding="utf-8")
        indice.append({"video": video.name, "carpeta": str(destino), **{k: v for k, v in info.items() if k != "caption"}})
        print(f"{video.name}: ficha en {destino / 'ficha.md'}")

    guardar_json(indice, args.out / "indice.json")
    print(f"Índice: {args.out / 'indice.json'} ({len(indice)} posts)")


if __name__ == "__main__":
    main()
