"""Montaje de un reel vertical a partir de un montaje.json: segmentos + voz + subtítulos y tarjetas de marca + mezcla.

Uso (con el Python del kit):
  python -I montar_reel.py trabajo/montaje.json            # borrador liviano 450x800 (por defecto)
  python -I montar_reel.py trabajo/montaje.json --final    # render final 1080x1920 (solo con el borrador aprobado)
  python -I montar_reel.py trabajo/montaje.json --solo 2,3 # regenera solo esos segmentos (numerados desde 0)
  python -I montar_reel.py trabajo/montaje.json --sin-segmentos   # reutiliza trabajo/montaje.mp4 (solo audio y gráficos)

Rutas del montaje.json y de marca/identidad.json son relativas a la carpeta del proyecto (la que contiene trabajo/).
Lecciones incorporadas (ver docs/aprendizajes.md): los cuadros con gráficos se componen en Python y se verifica el
número de cuadros; la mezcla usa ganancia fija por pista (sin normalizador dinámico) y un limitador suave.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from comun import herramienta  # noqa: E402

BASE = {"principal": "#FFFFFF", "secundario": "#333333", "acento": "#F2A33A", "claro": "#F5F5F5", "oscuro": "#111111", "blanco": "#FFFFFF"}
EXT_FOTO = {".jpg", ".jpeg", ".png", ".webp"}
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
           "zscale=t=bt709:m=bt709:r=tv,format=yuv420p")


def hex_rgb(valor: str) -> tuple:
    valor = valor.lstrip("#")
    return tuple(int(valor[i:i + 2], 16) for i in (0, 2, 4))


def ejecutar(cmd: list) -> str:
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    texto = r.stderr.decode("utf-8", "replace")
    if r.returncode:
        sys.stderr.write(texto[-1500:])
        raise SystemExit("ffmpeg falló: " + " ".join(map(str, cmd[:6])))
    return texto


class Montaje:
    def __init__(self, ruta_json: Path, final: bool, solo: list):
        self.cfg = json.loads(ruta_json.read_text(encoding="utf-8"))
        self.p = ruta_json.resolve().parent.parent  # carpeta del proyecto
        self.tr = self.p / "trabajo"
        self.norm = self.tr / "norm"
        self.norm.mkdir(parents=True, exist_ok=True)
        self.final, self.solo = final, solo
        self.fps = self.cfg.get("fps", 30)
        self.w, self.h = self.cfg.get("ancho", 1080), self.cfg.get("alto", 1920)
        self.ff = herramienta("ffmpeg")
        ident = self.p / "marca" / "identidad.json"
        self.ident = json.loads(ident.read_text(encoding="utf-8")) if ident.exists() else {}
        self.total = round(sum(s["duracion"] for s in self.cfg["segmentos"]), 3)

    # ---------- segmentos ----------
    def ruta(self, rel: str) -> Path:
        r = Path(rel)
        return r if r.is_absolute() else self.p / r

    def filtro_lut(self) -> str:
        lut = self.cfg.get("lut")
        if not lut:
            return ""
        ruta = str(self.ruta(lut)).replace("\\", "/").replace(":", "\\:")
        return f",lut3d=file='{ruta}'"

    def segmentos(self) -> None:
        lista = []
        base = [self.ff, "-v", "error", "-y"]
        cod = ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18"]
        recorte = f"scale={self.w}:{self.h}:force_original_aspect_ratio=increase:flags=lanczos,crop={self.w}:{self.h}"
        for i, s in enumerate(self.cfg["segmentos"]):
            out = self.norm / f"{i:02d}.mp4"
            lista.append(f"file '{out.as_posix()}'")
            if self.solo and i not in self.solo:
                continue
            n = round(s["duracion"] * self.fps)
            origen = self.ruta(s["archivo"])
            if origen.suffix.lower() in EXT_FOTO:
                vf = (f"scale={self.w * 4 // 3}:{self.h * 4 // 3}:force_original_aspect_ratio=increase,"
                      f"crop={self.w * 4 // 3}:{self.h * 4 // 3},"
                      f"zoompan=z='1+0.10*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={self.w}x{self.h}:fps={self.fps}"
                      f"{self.filtro_lut()},format=yuv420p")
                ejecutar(base + ["-loop", "1", "-framerate", str(self.fps), "-i", str(origen), "-vf", vf,
                                 "-frames:v", str(n)] + cod + [str(out)])
                continue
            vel = s.get("velocidad", 1)
            pre = (TONEMAP + ",") if s.get("hdr") else ""
            vf = f"setpts=PTS/{vel:.3f},fps={self.fps},{pre}{recorte}{self.filtro_lut()},format=yuv420p"
            ejecutar(base + ["-ss", f"{s['inicio']:.3f}", "-t", f"{s['duracion'] * vel + 0.2:.3f}", "-i", str(origen),
                             "-vf", vf, "-frames:v", str(n)] + cod + [str(out)])
            print("segmento", i, origen.name[:30], s["duracion"], flush=True)
        (self.tr / "lista.txt").write_text("\n".join(lista), encoding="utf-8")
        ejecutar([self.ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(self.tr / "lista.txt"),
                  "-c", "copy", str(self.tr / "montaje.mp4")])

    # ---------- audio ----------
    def lufs(self, args: list) -> float:
        err = ejecutar([self.ff, "-hide_banner", "-nostats"] + args + ["-f", "null", "-"])
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])

    def mezcla(self) -> None:
        """Ganancia fija por pista (objetivo -17 LUFS), compresor suave, mezcla y ajuste final a -14 LUFS."""
        objetivo = -17.0
        comp = "acompressor=threshold=-20dB:ratio=2:attack=10:release=150"
        cmd, filtros, pistas = [self.ff, "-v", "error", "-y"], [], ""
        voces = self.cfg.get("voces", [])
        for i, v in enumerate(voces):
            archivo = self.ruta(v["archivo"])
            recorte = ["-ss", str(v["desde"])] if v.get("desde") else []
            if v.get("duracion"):
                recorte += ["-t", str(v["duracion"])]
            mono = f"pan=mono|c0=0.5*c0+0.5*c1,highpass=f={v.get('pasaaltos', 80)}"
            g = objetivo - self.lufs(recorte + ["-i", str(archivo), "-map", "0:a:0", "-af", mono + ",ebur128"])
            cmd += recorte + ["-i", str(archivo)]
            fade = ""
            if v.get("duracion"):
                fade = f",afade=t=in:d=0.05,afade=t=out:st={v['duracion'] - 0.2:.2f}:d=0.2"
            filtros.append(f"[{i}:a:0]{mono},volume={g:.2f}dB,{comp}{fade},adelay={round(v['inicio'] * 1000)}:all=1[v{i}]")
            pistas += f"[v{i}]"
        if not voces:
            raise SystemExit("montaje.json no tiene 'voces'.")
        filtros.append(f"{pistas}amix=inputs={len(voces)}:normalize=0:duration=longest,apad,"
                       f"atrim=0:{self.total:.3f},aresample=48000[a]")
        pre = self.tr / "mezcla_pre.wav"
        ejecutar(cmd + ["-filter_complex", ";".join(filtros), "-map", "[a]", "-ac", "1", str(pre)])
        g = -14.0 - 3.01 - self.lufs(["-i", str(pre), "-af", "ebur128"])  # mono->estéreo (mismo canal x2) sube 3 LU
        ejecutar([self.ff, "-v", "error", "-y", "-i", str(pre), "-af",
                  f"volume={g:.2f}dB,alimiter=limit=0.89:attack=5:release=60:level=disabled,pan=stereo|c0=c0|c1=c0",
                  "-ar", "48000", str(self.tr / "mezcla.wav")])
        err = ejecutar([self.ff, "-hide_banner", "-nostats", "-i", str(self.tr / "mezcla.wav"),
                        "-af", "ebur128=peak=true", "-f", "null", "-"])
        print("mezcla:", re.findall(r"I:\s+-?[\d.]+ LUFS", err)[-1], re.findall(r"Peak:\s+-?[\d.]+ dBFS", err)[-1], flush=True)

    # ---------- gráficos ----------
    def color(self, nombre: str) -> tuple:
        paleta = {**BASE, **self.ident.get("colores", {})}
        valor = paleta.get(nombre, nombre)
        return hex_rgb(valor) if valor.startswith("#") else (255, 255, 255)

    def fuente(self, clave: str, tam: int) -> ImageFont.FreeTypeFont:
        ruta = self.ident.get("fuentes", {}).get(clave)
        if ruta and self.ruta(ruta).exists():
            return ImageFont.truetype(str(self.ruta(ruta)), tam)
        for respaldo in ("C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf"):  # modo edición directa
            if Path(respaldo).exists():
                if not getattr(self, "_aviso_fuente", False):
                    print("AVISO: sin fuente de marca; uso Arial. Registra tus fuentes en marca/identidad.json.", flush=True)
                    self._aviso_fuente = True
                return ImageFont.truetype(respaldo, tam)
        sys.exit(f"Falta la fuente '{clave}': ponla en marca/fuentes/ y regístrala en marca/identidad.json")

    def lienzo(self) -> Image.Image:
        return Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))

    def verificar_glifos(self, fuente, texto: str) -> None:
        """Avisa si la fuente no tiene un carácter (se dibujaría como un cuadro vacío)."""
        vacio = bytes(fuente.getmask("\uffff"))
        faltan = sorted({c for c in texto if c.strip() and bytes(fuente.getmask(c)) == vacio})
        if faltan:
            sys.exit(f"La fuente no tiene estos caracteres: {' '.join(faltan)}. Reescribe el texto o cambia de fuente.")

    def imagen_texto(self, texto: str, cfg: dict) -> Image.Image:
        """Texto centrado en 1-2 líneas, sin borde y con sombra suave difuminada."""
        tam, ancho = cfg.get("tamano", 64), cfg.get("ancho_max", 720)
        f = self.fuente(cfg.get("fuente", "subtitulos"), tam)
        self.verificar_glifos(f, texto)
        palabras = texto.split()
        lineas = [texto]
        if f.getlength(texto) > ancho and len(palabras) > 1:
            mejor = min(((max(f.getlength(" ".join(palabras[:i])), f.getlength(" ".join(palabras[i:]))),
                          [" ".join(palabras[:i]), " ".join(palabras[i:])]) for i in range(1, len(palabras))),
                        key=lambda x: x[0])
            lineas = mejor[1]
        if max(f.getlength(linea) for linea in lineas) > ancho + 60:
            print("AVISO: texto más ancho que la zona segura:", lineas, flush=True)
        alto = int(tam * 1.2)
        texto_im, sombra = self.lienzo(), self.lienzo()
        d, ds = ImageDraw.Draw(texto_im), ImageDraw.Draw(sombra)
        y = cfg.get("centro_y", 1352) - alto * len(lineas) // 2
        for linea in lineas:
            x = self.w / 2 - f.getlength(linea) / 2
            if cfg.get("sombra", True):
                ds.text((x, y + 4), linea, font=f, fill=self.color("oscuro") + (217,))
            d.text((x, y), linea, font=f, fill=self.color(cfg.get("color", "principal")) + (255,))
            y += alto
        base = self.lienzo()
        if cfg.get("sombra", True):
            sombra = sombra.filter(ImageFilter.GaussianBlur(9))
            base.alpha_composite(sombra)
            base.alpha_composite(sombra)
        base.alpha_composite(texto_im)
        return base

    def palabras(self, ruta: str, t0: float, hasta=None, desde: float = 0) -> list:
        cambios = self.cfg.get("subtitulos", {}).get("reemplazos", {})
        datos = json.loads(self.ruta(ruta).read_text(encoding="utf-8"))
        salida = []
        for seg in datos.get("segmentos", []):
            for w in seg.get("palabras", []):
                ini, fin = w["inicio"], w["fin"]
                if (hasta and ini >= hasta) or ini < desde:
                    continue
                texto = cambios.get(w["palabra"].strip(), w["palabra"].strip())
                if texto:
                    salida.append([texto, t0 + ini, t0 + fin])
        return salida

    def bloques(self) -> list:
        """Agrupa palabras en bloques de 2-4 palabras que respetan los cortes de frase."""
        todos = []
        for v in self.cfg.get("voces", []):
            if v.get("transcripcion"):
                desde = v.get("desde", 0)  # tiempos de la transcripción son del archivo completo: se desplazan al recorte
                todos += self.palabras(v["transcripcion"], v["inicio"] - desde, v.get("transcripcion_hasta"), desde)
        todos.sort(key=lambda w: w[1])
        bloques, act = [], []
        for i, w in enumerate(todos):
            act.append(w)
            largo = sum(len(x[0]) for x in act)
            fin_frase = w[0][-1] in ",.?!" or i == len(todos) - 1
            faltan = 0
            for x in todos[i + 1:]:
                faltan += 1
                if x[0][-1] in ",.?!":
                    break
            if fin_frase or ((len(act) >= 4 or largo >= 17) and faltan >= 2):
                fin = todos[i + 1][1] if i + 1 < len(todos) and todos[i + 1][1] - w[2] < .5 else w[2] + .25
                bloques.append((act[0][1], fin, " ".join(x[0] for x in act)))
                act = []
        return [(a, min(b, bloques[i + 1][0]) if i + 1 < len(bloques) else b, t) for i, (a, b, t) in enumerate(bloques)]

    def elementos(self) -> list:
        """Lista de (imagen, t0, t1, dy, dur): subtítulos y tarjetas con entrada que sube con un pequeño rebote."""
        elementos = []
        sub_cfg = self.ident.get("subtitulos", {})
        sub_cfg = {**sub_cfg, "fuente": "subtitulos"}
        bloques = self.bloques()
        (self.tr / "subtitulos.txt").write_text(
            "\n".join(f"{a:.2f}-{b:.2f} {t}" for a, b, t in bloques), encoding="utf-8")
        for a, b, t in bloques:
            elementos.append((self.imagen_texto(t, sub_cfg), a, b, 30, .13))
        for t in self.cfg.get("tarjetas", []):
            cfg = {"fuente": "titulos", "tamano": 80, "color": "principal", **t}
            elementos.append((self.imagen_texto(t["texto"], cfg), t["inicio"], t["fin"], 56, .22))
        return elementos

    @staticmethod
    def cuadro(elem, t: float):
        im, t0, _, dy, dur = elem
        p = min(max((t - t0) / dur, 0), 1)
        c1, c3 = 1.2, 2.2  # rebote suave (ease-out-back)
        ease = 1 + c3 * (p - 1) ** 3 + c1 * (p - 1) ** 2
        despl = round(dy * (1 - ease))
        if p >= 1:
            return im, 0, 0
        alfa = im.copy()
        alfa.putalpha(alfa.getchannel("A").point(lambda v: int(v * p)))
        return alfa, 0, despl

    def componer(self) -> Path:
        E = self.elementos()
        if self.final:
            salida = self.ruta(self.cfg.get("salida", "salida/reel_9x16_sin-musica.mp4"))
            vf, cod = "null", ["-crf", "17", "-preset", "medium", "-b:a", "320k"]
        else:
            salida = self.tr / "borrador.mp4"
            vf, cod = "scale=450:800", ["-crf", "28", "-preset", "veryfast", "-b:a", "128k"]
        salida.parent.mkdir(parents=True, exist_ok=True)
        cmd = [self.ff, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.w}x{self.h}",
               "-framerate", str(self.fps), "-i", "-", "-i", str(self.tr / "mezcla.wav"), "-vf", vf + ",format=yuv420p",
               "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-profile:v", "high", "-r", str(self.fps),
               "-c:a", "aac", "-movflags", "+faststart", "-t", str(self.total)] + cod + [str(salida)]
        log = open(self.tr / "ffmpeg_comp.log", "wb")
        out = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log)
        lec = subprocess.Popen([self.ff, "-v", "error", "-i", str(self.tr / "montaje.mp4"), "-an", "-vf", f"fps={self.fps}",
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        tam = self.w * self.h * 3
        esperados, escritos = round(self.total * self.fps), 0
        for n in range(esperados):
            buf = lec.stdout.read(tam)
            if len(buf) < tam:
                break
            t = n / self.fps
            activos = [e for e in E if e[1] <= t < e[2]]
            if activos:
                fr = Image.frombuffer("RGB", (self.w, self.h), buf, "raw", "RGB", 0, 1).copy()
                for e in activos:
                    im, x, y = self.cuadro(e, t)
                    fr.paste(im, (x, y), im)
                buf = fr.tobytes()
            out.stdin.write(buf)
            escritos += 1
        out.stdin.close()
        lec.stdout.close()
        lec.wait()
        log.close()
        if out.wait():
            raise SystemExit((self.tr / "ffmpeg_comp.log").read_text(encoding="utf-8", errors="replace")[-2000:])
        if escritos != esperados:
            raise SystemExit(f"Se perdieron cuadros: {escritos} de {esperados}. Revisa montaje.mp4 y la duración de los segmentos.")
        print("listo", salida, escritos, "cuadros (verificado)")
        return salida


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("montaje", type=Path)
    parser.add_argument("--final", action="store_true", help="render final (solo con el borrador aprobado)")
    parser.add_argument("--solo", default="", help="segmentos a regenerar, ej. 2,3")
    parser.add_argument("--sin-segmentos", action="store_true")
    args = parser.parse_args()
    m = Montaje(args.montaje, args.final, [int(x) for x in args.solo.split(",") if x != ""])
    if not args.sin_segmentos:
        m.segmentos()
    m.mezcla()
    m.componer()


if __name__ == "__main__":
    main()
