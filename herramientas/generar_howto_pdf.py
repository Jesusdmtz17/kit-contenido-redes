"""Genera el how-to del kit en PDF (para leerlo con calma sin GitHub).

Uso: <KIT_HOME>\\venv\\Scripts\\python.exe -I herramientas\\generar_howto_pdf.py --salida "C:\\ruta\\Kit - How-to.pdf"
Convierte docs/HOWTO.md a HTML (librería markdown) y lo imprime a PDF con Edge o Chrome en modo headless.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #1d1d1f; }
h1 { font-size: 24pt; border-bottom: 3px solid #5A2D12; padding-bottom: 6px; }
h2 { font-size: 16pt; margin-top: 26px; color: #5A2D12; page-break-after: avoid; }
h3 { font-size: 12.5pt; page-break-after: avoid; }
code { background: #f3f0ea; padding: 1px 4px; border-radius: 3px; font-family: Consolas, monospace; font-size: 9.5pt; }
pre { background: #f3f0ea; padding: 10px; border-radius: 6px; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 10pt; }
th, td { border: 1px solid #cfc8bb; padding: 5px 8px; vertical-align: top; text-align: left; }
th { background: #efe9dc; }
tr { page-break-inside: avoid; }
blockquote { border-left: 4px solid #F2A33A; margin-left: 0; padding-left: 12px; color: #444; }
"""


def navegador() -> str:
    candidatos = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]
    for c in candidatos:
        if Path(c).exists():
            return c
    sys.exit("No encontré Edge ni Chrome para generar el PDF.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--fuente", type=Path, default=Path(__file__).resolve().parent.parent / "docs" / "HOWTO.md")
    args = parser.parse_args()
    cuerpo = markdown.markdown(args.fuente.read_text(encoding="utf-8"), extensions=["tables", "fenced_code", "sane_lists"])
    html = f"<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><title>Kit de contenido: how-to</title><style>{CSS}</style></head><body>{cuerpo}</body></html>"
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "howto.html"
        pagina.write_text(html, encoding="utf-8")
        perfil = Path(tmp) / "perfil"
        cmd = [navegador(), "--headless=new", "--disable-gpu", f"--user-data-dir={perfil}", "--no-pdf-header-footer",
               f"--print-to-pdf={args.salida.resolve()}", pagina.as_uri()]
        subprocess.run(cmd, capture_output=True, timeout=120)
    if not args.salida.exists() or args.salida.stat().st_size < 5000:
        sys.exit("No se generó el PDF.")
    print("PDF listo:", args.salida)


if __name__ == "__main__":
    main()
