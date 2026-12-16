"""Carrusel de Instagram (1080x1440, 3:4) a partir de un carrusel.json y la identidad de marca.

Uso (con el Python del kit):
  python -I carrusel.py trabajo/carrusel.json [--salida salida/carrusel]

carrusel.json:
{
  "lut_css": {"contraste": 1.06, "saturacion": 1.06, "brillo": 0.98},      (opcional: look de marca)
  "slides": [
    {"foto": "brutos/foto1.jpg", "foco_y": 0.5, "zoom": 1.0,
     "titulo": "Cuánto cuesta ir a X", "etiqueta": "Parte 1",
     "precio": "$25", "precio_extra": "aprox. 61.500 COP", "tip": "Compra en la web oficial"}
  ]
}
Todos los campos de texto son opcionales. Colores y fuentes salen de marca/identidad.json (fuentes "titulos" y
"subtitulos"). Zona segura: 100 px a los lados y 120 arriba/abajo. Poco texto por imagen: lo largo va al caption.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H, M, MV = 1080, 1440, 100, 120
BASE = {"principal": "#FFFFFF", "secundario": "#333333", "acento": "#F2A33A", "claro": "#F5F5F5", "oscuro": "#111111", "blanco": "#FFFFFF"}


def hex_rgb(valor: str) -> tuple:
    valor = valor.lstrip("#")
    return tuple(int(valor[i:i + 2], 16) for i in (0, 2, 4))


class Carrusel:
    def __init__(self, ruta_json: Path):
        self.cfg = json.loads(ruta_json.read_text(encoding="utf-8"))
        self.p = ruta_json.resolve().parent.parent
        ident = self.p / "marca" / "identidad.json"
        self.ident = json.loads(ident.read_text(encoding="utf-8")) if ident.exists() else {}  # sin marca: colores y fuente base

    def color(self, nombre: str) -> tuple:
        paleta = {**BASE, **self.ident.get("colores", {})}
        return hex_rgb(paleta.get(nombre, nombre))

    def fuente(self, clave: str, tam: int) -> ImageFont.FreeTypeFont:
        ruta = self.ident.get("fuentes", {}).get(clave)
        if ruta and (self.p / ruta).exists():
            return ImageFont.truetype(str(self.p / ruta), tam)
        for respaldo in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):
            if Path(respaldo).exists():
                return ImageFont.truetype(respaldo, tam)
        sys.exit(f"Falta la fuente '{clave}' (marca/identidad.json).")

    def foto(self, s: dict) -> Image.Image:
        im = ImageOps.exif_transpose(Image.open(self.p / s["foto"])).convert("RGB")
        esc = max(W / im.width, H / im.height) * s.get("zoom", 1.0)
        im = im.resize((round(im.width * esc), round(im.height * esc)), Image.LANCZOS)
        top, left = int((im.height - H) * s.get("foco_y", 0.5)), (im.width - W) // 2
        im = im.crop((left, top, left + W, top + H))
        look = self.cfg.get("lut_css")
        if look:
            im = ImageEnhance.Contrast(im).enhance(look.get("contraste", 1))
            im = ImageEnhance.Color(im).enhance(look.get("saturacion", 1))
            im = ImageEnhance.Brightness(im).enhance(look.get("brillo", 1))
        return im.convert("RGBA")

    def degradado(self, im: Image.Image, lado: str, alto: int, alfa: int = 215) -> None:
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(capa)
        oscuro = self.color("oscuro")
        for i in range(alto):
            a = int(alfa * (1 - i / alto) ** 1.4)
            y = i if lado == "arriba" else H - 1 - i
            d.line([(0, y), (W, y)], fill=oscuro + (a,))
        im.alpha_composite(capa)

    def ajustar(self, d, texto: str, clave: str, tam: int, ancho: int):
        """Parte el texto en líneas que caben en `ancho` y devuelve (fuente, líneas)."""
        f = self.fuente(clave, tam)
        lineas, actual = [], ""
        for palabra in texto.split():
            prueba = (actual + " " + palabra).strip()
            if d.textlength(prueba, font=f) <= ancho:
                actual = prueba
            else:
                lineas.append(actual)
                actual = palabra
        return f, lineas + [actual]

    def slide(self, s: dict, n: int, total: int) -> Image.Image:
        im = self.foto(s)
        self.degradado(im, "abajo", 760)
        if s.get("etiqueta"):
            self.degradado(im, "arriba", 300, 160)
        d = ImageDraw.Draw(im)
        y = H - MV
        if s.get("tip"):
            f, lineas = self.ajustar(d, s["tip"], "subtitulos", 34, W - 2 * M - 80)
            alto = len(lineas) * 44 + 40
            y -= alto
            d.rounded_rectangle([M, y, W - M, y + alto], 18, fill=self.color("claro"))
            for i, linea in enumerate(lineas):
                d.text((M + 40, y + 20 + i * 44), linea, font=f, fill=self.color("secundario"))
            y -= 30
        if s.get("precio"):
            fp = self.fuente("titulos", 110)
            if s.get("precio_extra"):
                fe = self.fuente("subtitulos", 38)
                y -= 50
                d.text((M, y), s["precio_extra"], font=fe, fill=self.color("claro"))
                y -= 20
            y -= 120
            d.text((M, y), s["precio"], font=fp, fill=self.color("principal"))
            y -= 20
        if s.get("titulo"):
            f, lineas = self.ajustar(d, s["titulo"].upper(), "titulos", 84, W - 2 * M)
            for linea in reversed(lineas):
                y -= 96
                d.text((M, y), linea, font=f, fill=self.color("principal"))
        if s.get("etiqueta"):
            fe = self.fuente("subtitulos", 40)
            ancho = d.textlength(s["etiqueta"], font=fe) + 60
            d.rounded_rectangle([M, MV, M + ancho, MV + 70], 12, fill=self.color("secundario"))
            d.text((M + 30, MV + 12), s["etiqueta"], font=fe, fill=self.color("claro"))
        if total > 1 and n < total:
            fn = self.fuente("subtitulos", 30)
            txt = f"{n}/{total}"
            d.rounded_rectangle([W - M - 110, MV, W - M, MV + 56], 28, fill=self.color("oscuro") + (190,))
            d.text((W - M - 110 + (110 - d.textlength(txt, font=fn)) / 2, MV + 10), txt, font=fn, fill=self.color("blanco"))
        return im.convert("RGB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("carrusel", type=Path)
    parser.add_argument("--salida", type=Path)
    args = parser.parse_args()
    c = Carrusel(args.carrusel)
    destino = args.salida or (c.p / "salida" / "carrusel")
    destino.mkdir(parents=True, exist_ok=True)
    slides = c.cfg["slides"]
    for i, s in enumerate(slides, 1):
        ruta = destino / f"slide_{i:02d}.jpg"
        c.slide(s, i, len(slides)).save(ruta, quality=92)
        print("listo", ruta)


if __name__ == "__main__":
    main()
