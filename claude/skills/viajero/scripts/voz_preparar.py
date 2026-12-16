"""Prepara las notas de voz del usuario como referencias para clonar su voz: convierte a WAV mono, normaliza,
quita silencios largos y elige los mejores fragmentos (voz continua y poco ruido).

Uso: python -I voz_preparar.py <carpeta_muestras> --out <carpeta_referencias> [--largo 12] [--top 5]
"""
import argparse
import sys
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_AUDIO, EXT_VIDEO, ejecutar, guardar_json, herramienta, listar  # noqa: E402

TASA = 24000
VENTANA = 0.05


def a_wav_limpio(origen: Path, destino: Path) -> None:
    filtro = ("highpass=f=70,silenceremove=start_periods=1:start_threshold=-45dB:"
              "stop_periods=-1:stop_duration=0.5:stop_threshold=-45dB,loudnorm=I=-20:TP=-2")
    ejecutar([herramienta("ffmpeg"), "-v", "error", "-y", "-i", str(origen), "-vn", "-ac", "1", "-ar", str(TASA),
              "-af", filtro, str(destino)])


def leer(ruta: Path) -> np.ndarray:
    with wave.open(str(ruta)) as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768


def escribir(ruta: Path, audio: np.ndarray) -> None:
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(TASA)
        w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())


def puntuar(fragmento: np.ndarray) -> dict:
    """SNR aproximado (energía alta vs. piso de ruido) y proporción de ventanas con voz."""
    n = int(TASA * VENTANA)
    ventanas = fragmento[: len(fragmento) // n * n].reshape(-1, n)
    energia = 10 * np.log10(np.mean(ventanas ** 2, axis=1) + 1e-10)
    piso, alto = np.percentile(energia, 10), np.percentile(energia, 90)
    con_voz = float(np.mean(energia > piso + 10))
    return {"snr_db": round(float(alto - piso), 1), "voz": round(con_voz, 2),
            "puntaje": round(float((alto - piso) * con_voz), 1)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--largo", type=float, default=12.0, help="segundos por referencia (8-15)")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()

    limpios = args.out / "limpios"
    limpios.mkdir(parents=True, exist_ok=True)
    pausa = np.zeros(int(TASA * 0.3), dtype=np.float32)
    piezas = []
    for origen in listar(args.carpeta, EXT_AUDIO | EXT_VIDEO):
        destino = limpios / f"{origen.stem}.wav"
        try:
            a_wav_limpio(origen, destino)
        except RuntimeError as error:
            print(f"{origen.name}: ERROR {error}")
            continue
        audio = leer(destino)
        piezas += [audio, pausa]
        print(f"{origen.name}: {len(audio) / TASA:.1f} s de voz útil")
    if not piezas:
        sys.exit("No se pudo leer ninguna muestra.")

    # Las notas de voz suelen ser cortas: se unen todas y se buscan las mejores ventanas en el conjunto
    todo = np.concatenate(piezas)
    escribir(args.out / "todas.wav", todo)
    paso = int(args.largo * TASA)
    candidatos = []
    for i in range(0, max(len(todo) - paso + 1, 1), paso // 3):
        trozo = todo[i:i + paso]
        if len(trozo) >= paso * 0.8:
            candidatos.append({"origen": "todas.wav", "inicio": round(i / TASA, 1), "audio": trozo, **puntuar(trozo)})
    print(f"Total: {len(todo) / TASA:.1f} s (unido en {args.out / 'todas.wav'})")

    mejores = sorted(candidatos, key=lambda c: c["puntaje"], reverse=True)[: args.top]
    resumen = []
    for n, c in enumerate(mejores, 1):
        ruta = args.out / f"ref_{n:02d}.wav"
        escribir(ruta, c.pop("audio"))
        resumen.append({"archivo": ruta.name, **c})
        print(f"{ruta.name}: {c['origen']} desde {c['inicio']} s | SNR {c['snr_db']} dB | voz {c['voz']:.0%}")
    guardar_json(resumen, args.out / "referencias.json")
    if not mejores:
        print("No hubo fragmentos útiles: se necesitan grabaciones de al menos 10 s de voz continua.")


if __name__ == "__main__":
    main()
