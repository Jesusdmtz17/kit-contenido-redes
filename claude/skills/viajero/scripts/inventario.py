"""Inventario de los clips en bruto: duración, resolución real, fps, HDR, audio, cámara probable y GPS.

Uso: python -I inventario.py <carpeta_brutos> [--out inventario.json]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_VIDEO, ffprobe, fmt_tiempo, guardar_json, listar  # noqa: E402

TRANSFER_HDR = {"arib-std-b67", "smpte2084"}


def detectar_camara(etiquetas: dict, ancho: int, alto: int) -> str:
    texto = " ".join(f"{k}={v}" for k, v in etiquetas.items()).lower()
    if "apple" in texto or "iphone" in texto:
        return "iphone"
    if "insta360" in texto or "arashi" in texto:
        return "insta360"
    if "akaso" in texto:
        return "akaso"
    return "desconocida"


def rotacion(stream: dict) -> int:
    for dato in stream.get("side_data_list", []):
        if "rotation" in dato:
            return abs(int(float(dato["rotation"])))
    return abs(int(stream.get("tags", {}).get("rotate", 0)))


def fps(stream: dict, clave: str) -> float:
    num, _, den = stream.get(clave, "0/1").partition("/")
    return round(float(num) / float(den or 1), 3) if float(den or 1) else 0.0


def describir(ruta: Path) -> dict:
    info = ffprobe(ruta)
    video = next((s for s in info["streams"] if s.get("codec_type") == "video"), None)
    if video is None:
        return {"archivo": ruta.name, "error": "sin pista de video"}
    etiquetas = {**info["format"].get("tags", {}), **video.get("tags", {})}
    ancho, alto = video.get("width", 0), video.get("height", 0)
    if rotacion(video) in (90, 270):
        ancho, alto = alto, ancho
    fps_medio, fps_nominal = fps(video, "avg_frame_rate"), fps(video, "r_frame_rate")
    gps = next((v for k, v in etiquetas.items() if "location" in k.lower() or "iso6709" in k.lower()), None)
    return {
        "archivo": ruta.name,
        "duracion": round(float(info["format"].get("duration", 0)), 2),
        "ancho": ancho,
        "alto": alto,
        "orientacion": "vertical" if alto > ancho else "horizontal",
        "fps": fps_medio,
        "fps_variable": abs(fps_medio - fps_nominal) > 0.5,
        "codec": video.get("codec_name"),
        "hdr": video.get("color_transfer") in TRANSFER_HDR,
        "color_transfer": video.get("color_transfer"),
        "tiene_audio": any(s.get("codec_type") == "audio" for s in info["streams"]),
        "camara": detectar_camara(etiquetas, ancho, alto),
        "gps": gps,
        "fecha": etiquetas.get("creation_time") or etiquetas.get("com.apple.quicktime.creationdate"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()

    crudos_360 = list(args.carpeta.glob("*.insv")) if args.carpeta.is_dir() else []
    if crudos_360:
        print(f"AVISO: {len(crudos_360)} archivos .insv sin reencuadrar. Expórtalos planos desde Insta360 Studio.")

    clips = []
    for ruta in listar(args.carpeta, EXT_VIDEO):
        try:
            clips.append(describir(ruta))
        except (RuntimeError, ValueError, KeyError) as error:
            clips.append({"archivo": ruta.name, "error": str(error)[:300]})

    print("| # | Archivo | Duración | Resolución | fps | HDR | Audio | Cámara | GPS |")
    print("|---|---|---|---|---|---|---|---|---|")
    for i, c in enumerate(clips, 1):
        if "error" in c:
            print(f"| {i} | {c['archivo']} | ERROR: {c['error'][:60]} | | | | | | |")
            continue
        vfr = " (variable)" if c["fps_variable"] else ""
        print(f"| {i} | {c['archivo']} | {fmt_tiempo(c['duracion'])} | {c['ancho']}x{c['alto']} | {c['fps']}{vfr} | "
              f"{'sí' if c['hdr'] else 'no'} | {'sí' if c['tiene_audio'] else 'no'} | {c['camara']} | "
              f"{'sí' if c['gps'] else 'no'} |")
    total = sum(c.get("duracion", 0) for c in clips)
    print(f"\nTotal: {len(clips)} clips, {fmt_tiempo(total)} de material")

    if args.out:
        guardar_json({"carpeta": str(args.carpeta), "clips": clips}, args.out)
        print(f"Guardado en {args.out}")


if __name__ == "__main__":
    main()
