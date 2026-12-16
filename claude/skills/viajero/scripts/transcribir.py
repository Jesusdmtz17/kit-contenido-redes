"""Transcripción local con el filtro whisper de FFmpeg (whisper.cpp), con tiempos por palabra.
Genera .json (segmentos con palabras), .srt y .txt.

Uso: python -I transcribir.py <archivo_o_carpeta> --out <carpeta> [--modelo small] [--idioma es]
Modelos en <KIT_HOME>/modelos/ggml-<modelo>.bin (small por defecto; medium es más preciso y lento).
Se usa FFmpeg en vez de faster-whisper porque Smart App Control bloquea las DLL de ctranslate2/PyAV en algunos equipos.
"""
import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from comun import EXT_AUDIO, EXT_VIDEO, KIT_HOME, guardar_json, herramienta, listar, ruta_filtro  # noqa: E402

MODELOS = KIT_HOME / "modelos"
PAUSA_SEGMENTO = 0.6
MAX_PALABRAS = 14
LINEA_JSON = re.compile(r'^\{"start":(\d+),"end":(\d+),"text":"(.*)"\}$')


def palabras_whisper(archivo: Path, modelo: str, idioma: str) -> list:
    ruta_modelo = MODELOS / f"ggml-{modelo}.bin"
    if not ruta_modelo.exists():
        sys.exit(f"Falta el modelo {ruta_modelo}. Descárgalo de huggingface.co/ggerganov/whisper.cpp")
    with tempfile.TemporaryDirectory() as tmp:
        filtro = (f"whisper=model='{ruta_filtro(ruta_modelo)}':language={idioma}:queue=20:use_gpu=false:"
                  f"destination=palabras.json:format=json:max_len=1")
        cmd = [herramienta("ffmpeg"), "-v", "error", "-y", "-i", str(archivo.resolve()), "-vn", "-af", filtro, "-f", "null", "-"]
        resultado = subprocess.run(cmd, cwd=tmp, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if resultado.returncode != 0:
            raise RuntimeError(resultado.stderr[-800:])
        lineas = (Path(tmp) / "palabras.json").read_text(encoding="utf-8").splitlines()
    palabras = []
    for linea in lineas:
        dato = leer_linea(linea)
        texto = dato.get("text", "").strip().strip('"')
        if texto:
            palabras.append({"inicio": dato["start"] / 1000, "fin": dato["end"] / 1000, "palabra": texto})
    return palabras


def leer_linea(linea: str) -> dict:
    """whisper.cpp a veces deja comillas sin escapar dentro de "text"; se recupera con una expresión regular."""
    if not linea.strip():
        return {}
    try:
        return json.loads(linea)
    except json.JSONDecodeError:
        encontrado = LINEA_JSON.match(linea.strip())
        if not encontrado:
            return {}
        return {"start": int(encontrado[1]), "end": int(encontrado[2]), "text": encontrado[3]}


def agrupar(palabras: list) -> list:
    """Une palabras en segmentos cortando en pausas o al llegar a MAX_PALABRAS."""
    segmentos, actual = [], []
    for palabra in palabras:
        if actual and (palabra["inicio"] - actual[-1]["fin"] > PAUSA_SEGMENTO or len(actual) >= MAX_PALABRAS):
            segmentos.append(actual)
            actual = []
        actual.append(palabra)
    if actual:
        segmentos.append(actual)
    return [{"inicio": round(s[0]["inicio"], 2), "fin": round(s[-1]["fin"], 2),
             "texto": " ".join(p["palabra"] for p in s), "palabras": s} for s in segmentos]


def transcribir(archivo: Path, modelo: str = "small", idioma: str = "es") -> dict:
    segmentos = agrupar(palabras_whisper(archivo, modelo, idioma))
    return {"archivo": archivo.name, "idioma": idioma, "modelo": modelo, "segmentos": segmentos}


def a_srt(datos: dict) -> str:
    def t(s: float) -> str:
        h, resto = divmod(s, 3600)
        m, seg = divmod(resto, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(seg):02d},{int(round((seg % 1) * 1000)) % 1000:03d}"
    bloques = [f"{i}\n{t(s['inicio'])} --> {t(s['fin'])}\n{s['texto']}\n" for i, s in enumerate(datos["segmentos"], 1)]
    return "\n".join(bloques)


def guardar(datos: dict, carpeta: Path, nombre: str) -> Path:
    destino = carpeta / f"{nombre}.json"
    guardar_json(datos, destino)
    (carpeta / f"{nombre}.srt").write_text(a_srt(datos), encoding="utf-8")
    texto = "\n".join(f"[{s['inicio']:.1f}-{s['fin']:.1f}] {s['texto']}" for s in datos["segmentos"])
    (carpeta / f"{nombre}.txt").write_text(texto, encoding="utf-8")
    return destino


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--modelo", default="small")
    parser.add_argument("--idioma", default="es")
    args = parser.parse_args()

    for archivo in listar(args.entrada, EXT_VIDEO | EXT_AUDIO):
        try:
            datos = transcribir(archivo, args.modelo, args.idioma)
        except (RuntimeError, ValueError) as error:
            print(f"{archivo.name}: ERROR {error}")
            continue
        destino = guardar(datos, args.out, archivo.stem)
        palabras = sum(len(s["palabras"]) for s in datos["segmentos"])
        print(f"{archivo.name}: {len(datos['segmentos'])} segmentos, {palabras} palabras -> {destino}")


if __name__ == "__main__":
    main()
