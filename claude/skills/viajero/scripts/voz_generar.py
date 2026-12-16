"""Genera la voz en off con la voz clonada del usuario (Chatterbox Multilingual, español), frase por frase.

Uso (con el Python de venv-voz):
  python -I voz_generar.py --texto voz.txt --ref ref_01.wav --out voz_clonada.wav
         [--exageracion 0.5] [--cfg 0.5] [--semilla 0] [--solo 3,7]
Una línea en blanco en el texto marca un cambio de bloque (pausa más larga).
--solo regenera únicamente esas frases (numeradas desde 1) y vuelve a unir todo.
"""
import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PAUSA_FRASE = 0.25
PAUSA_BLOQUE = 0.5


def frases(texto: str) -> list:
    """Devuelve [(frase, es_fin_de_bloque)]."""
    resultado = []
    for bloque in re.split(r"\n\s*\n", texto.strip()):
        partes = [p.strip() for p in re.split(r"(?<=[.!?…])\s+", bloque.replace("\n", " ")) if p.strip()]
        resultado += [(p, i == len(partes) - 1) for i, p in enumerate(partes)]
    return resultado


def cargar_modelo():
    try:
        import torch
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    except ImportError as error:
        sys.exit(f"Chatterbox no está instalado en este entorno ({error}). Ver la skill viajero-voz.")
    return torch, ChatterboxMultilingualTTS.from_pretrained(device="cpu")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--texto", type=Path, required=True)
    parser.add_argument("--ref", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exageracion", type=float, default=0.5)
    parser.add_argument("--cfg", type=float, default=0.5)
    parser.add_argument("--semilla", type=int, default=0)
    parser.add_argument("--solo", default="", help="números de frase a regenerar, ej. 3,7")
    args = parser.parse_args()

    lista = frases(args.texto.read_text(encoding="utf-8-sig"))
    carpeta = args.out.parent / "frases"
    carpeta.mkdir(parents=True, exist_ok=True)
    solo = {int(n) for n in args.solo.split(",") if n.strip()}

    torch, modelo = cargar_modelo()
    import torchaudio

    for n, (frase, _) in enumerate(lista, 1):
        ruta = carpeta / f"{n:02d}.wav"
        if ruta.exists() and n not in solo and (solo or ruta.stat().st_mtime > args.texto.stat().st_mtime):
            continue
        torch.manual_seed(args.semilla + n)
        audio = modelo.generate(frase, language_id="es", audio_prompt_path=str(args.ref),
                                exaggeration=args.exageracion, cfg_weight=args.cfg)
        torchaudio.save(str(ruta), audio, modelo.sr)
        print(f"{n:02d}: {frase}")

    piezas = []
    for n, (_, fin_bloque) in enumerate(lista, 1):
        audio, tasa = torchaudio.load(str(carpeta / f"{n:02d}.wav"))
        silencio = torch.zeros(1, int(tasa * (PAUSA_BLOQUE if fin_bloque else PAUSA_FRASE)))
        piezas += [audio, silencio]
    final = torch.cat(piezas[:-1], dim=1)
    torchaudio.save(str(args.out), final, tasa)
    print(f"Voz final: {args.out} ({final.shape[1] / tasa:.1f} s, {len(lista)} frases)")


if __name__ == "__main__":
    main()
