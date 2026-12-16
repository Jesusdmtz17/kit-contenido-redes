"""Utilidades compartidas por los scripts del estudio: localizar FFmpeg, ejecutar comandos y listar medios."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Carpeta de herramientas del kit (venv, modelos de Whisper, perfil del navegador). Se puede cambiar con la variable KIT_HOME.
KIT_HOME = Path(os.environ.get("KIT_HOME") or (Path.home() / ".kit-contenido"))

EXT_VIDEO = {".mp4", ".mov", ".m4v", ".mkv", ".avi", ".mts"}
EXT_AUDIO = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".opus", ".flac", ".caf"}


def herramienta(nombre: str) -> str:
    """Devuelve la ruta de ffmpeg/ffprobe aunque el PATH de la sesión no se haya refrescado tras instalarlo."""
    ruta = shutil.which(nombre)
    if ruta:
        return ruta
    local = Path(os.environ.get("LOCALAPPDATA", ""))
    enlace = local / "Microsoft" / "WinGet" / "Links" / f"{nombre}.exe"
    if enlace.exists():
        return str(enlace)
    for exe in (local / "Microsoft" / "WinGet" / "Packages").glob(f"Gyan.FFmpeg*/**/bin/{nombre}.exe"):
        return str(exe)
    sys.exit(f"No se encontró {nombre}. Instálalo con: winget install Gyan.FFmpeg")


def ejecutar(cmd: list, capturar: bool = True) -> subprocess.CompletedProcess:
    """Ejecuta un comando y falla con un mensaje claro si devuelve error."""
    resultado = subprocess.run(cmd, capture_output=capturar, text=True, encoding="utf-8", errors="replace")
    if resultado.returncode != 0:
        detalle = (resultado.stderr or "")[-1500:]
        raise RuntimeError(f"Falló: {Path(cmd[0]).name} {' '.join(map(str, cmd[1:4]))}...\n{detalle}")
    return resultado


def ffprobe(ruta: Path) -> dict:
    cmd = [herramienta("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(ruta)]
    return json.loads(ejecutar(cmd).stdout)


def duracion(ruta: Path) -> float:
    return float(ffprobe(ruta)["format"].get("duration", 0))


def orden_natural(ruta: Path) -> list:
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", ruta.name)]


def listar(carpeta: Path, extensiones: set) -> list:
    if carpeta.is_file():
        return [carpeta]
    if not carpeta.is_dir():
        sys.exit(f"No existe la carpeta: {carpeta}")
    archivos = [p for p in carpeta.iterdir() if p.suffix.lower() in extensiones]
    return sorted(archivos, key=orden_natural)


def ruta_filtro(ruta: Path) -> str:
    """Escapa una ruta de Windows para usarla dentro de un filtro de FFmpeg (fontfile, lut3d...)."""
    return str(ruta).replace("\\", "/").replace(":", "\\:")


def guardar_json(datos, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def fmt_tiempo(segundos: float) -> str:
    m, s = divmod(max(segundos, 0), 60)
    return f"{int(m):02d}:{s:05.2f}"
