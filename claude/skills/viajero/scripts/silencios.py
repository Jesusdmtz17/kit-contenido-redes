"""Limpia un clip donde el usuario habla a cámara: propone qué conservar (sin silencios largos ni muletillas
aisladas) a partir de la transcripción por palabras, y opcionalmente aplica los cortes.

Uso:
  python -I silencios.py <clip> --transcripcion <json> --out cortes.json            (solo propone)
  python -I silencios.py <clip> --transcripcion <json> --out cortes.json --aplicar salida.mp4
Las repeticiones (frases dichas dos veces) las decide Claude leyendo el plan; edita cortes.json antes de --aplicar.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import duracion, ejecutar, fmt_tiempo, guardar_json, herramienta  # noqa: E402

MULETILLAS = {"eh", "ehh", "em", "emm", "mmm", "mm", "este", "ah", "eeh"}
PAUSA_MAX = 0.6
AIRE = 0.12
FUNDIDO = 0.03


def limpiar(palabra: str) -> str:
    return palabra.lower().strip(".,;:¿?¡!\"' ")


def proponer(palabras: list, total: float) -> tuple:
    utiles = [p for p in palabras if limpiar(p["palabra"]) not in MULETILLAS]
    quitadas = [p["palabra"] for p in palabras if limpiar(p["palabra"]) in MULETILLAS]
    segmentos = []
    for p in utiles:
        if segmentos and p["inicio"] - segmentos[-1]["fin"] <= PAUSA_MAX:
            segmentos[-1]["fin"] = p["fin"]
            segmentos[-1]["texto"] += " " + p["palabra"]
        else:
            segmentos.append({"inicio": p["inicio"], "fin": p["fin"], "texto": p["palabra"]})
    for s in segmentos:
        s["inicio"] = round(max(0.0, s["inicio"] - AIRE), 2)
        s["fin"] = round(min(total, s["fin"] + AIRE), 2)
    return segmentos, quitadas


def aplicar(clip: Path, segmentos: list, salida: Path) -> None:
    partes, entradas = [], []
    for i, s in enumerate(segmentos):
        largo = s["fin"] - s["inicio"]
        partes.append(f"[0:v]trim={s['inicio']}:{s['fin']},setpts=PTS-STARTPTS[v{i}];"
                      f"[0:a]atrim={s['inicio']}:{s['fin']},asetpts=PTS-STARTPTS,"
                      f"afade=t=in:d={FUNDIDO},afade=t=out:st={max(largo - FUNDIDO, 0):.3f}:d={FUNDIDO}[a{i}];")
        entradas.append(f"[v{i}][a{i}]")
    grafo = "".join(partes) + "".join(entradas) + f"concat=n={len(segmentos)}:v=1:a=1[v][a]"
    salida.parent.mkdir(parents=True, exist_ok=True)
    ejecutar([herramienta("ffmpeg"), "-v", "error", "-y", "-i", str(clip), "-filter_complex", grafo,
              "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
              "-c:a", "aac", "-b:a", "320k", str(salida)])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("clip", type=Path)
    parser.add_argument("--transcripcion", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--aplicar", type=Path, help="si se indica, corta el clip usando --out (editable)")
    args = parser.parse_args()

    if args.aplicar and args.out.exists():
        segmentos = json.loads(args.out.read_text(encoding="utf-8"))["segmentos"]
        aplicar(args.clip, segmentos, args.aplicar)
        print(f"Clip limpio: {args.aplicar} ({fmt_tiempo(duracion(args.aplicar))})")
        return

    datos = json.loads(args.transcripcion.read_text(encoding="utf-8"))
    palabras = [p for s in datos["segmentos"] for p in s["palabras"]]
    total = duracion(args.clip)
    segmentos, quitadas = proponer(palabras, total)
    guardar_json({"clip": args.clip.name, "segmentos": segmentos, "muletillas_quitadas": quitadas}, args.out)

    conservado = sum(s["fin"] - s["inicio"] for s in segmentos)
    print(f"Original {fmt_tiempo(total)} -> limpio {fmt_tiempo(conservado)} ({len(segmentos)} segmentos)")
    for i, s in enumerate(segmentos, 1):
        print(f"{i:>2}. [{fmt_tiempo(s['inicio'])}-{fmt_tiempo(s['fin'])}] {s['texto']}")
    if quitadas:
        print(f"Muletillas quitadas: {', '.join(quitadas)}")
    print(f"Plan en {args.out}. Revisa repeticiones, edita si hace falta y ejecuta con --aplicar.")


if __name__ == "__main__":
    main()
