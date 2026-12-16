"""Crea un LUT 3D (.cube) que replica un filtro CSS contrast() saturate() brightness(), aplicado en ese orden
(el orden en que el navegador aplica la lista de filtros). Sirve para llevar a video el look aprobado en imágenes.

Uso: python -I crear_lut.py --contraste 1.06 --saturacion 1.06 --brillo 0.98 --out marca.cube [--tamano 33]
"""
import argparse
from pathlib import Path

import numpy as np

# Coeficientes de luminancia de la especificación Filter Effects (saturate)
LR, LG, LB = 0.2126, 0.7152, 0.0722


def matriz_saturacion(s: float) -> np.ndarray:
    return np.array([
        [LR + (1 - LR) * s, LG - LG * s, LB - LB * s],
        [LR - LR * s, LG + (1 - LG) * s, LB - LB * s],
        [LR - LR * s, LG - LG * s, LB + (1 - LB) * s],
    ])


def aplicar(rgb: np.ndarray, contraste: float, saturacion: float, brillo: float) -> np.ndarray:
    resultado = np.clip((rgb - 0.5) * contraste + 0.5, 0, 1)
    resultado = np.clip(resultado @ matriz_saturacion(saturacion).T, 0, 1)
    return np.clip(resultado * brillo, 0, 1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contraste", type=float, default=1.0)
    parser.add_argument("--saturacion", type=float, default=1.0)
    parser.add_argument("--brillo", type=float, default=1.0)
    parser.add_argument("--tamano", type=int, default=33)
    parser.add_argument("--titulo", default="Look de marca")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    n = args.tamano
    valores = np.linspace(0, 1, n)
    # Formato .cube: el rojo varía más rápido, luego el verde y por último el azul
    b, g, r = np.meshgrid(valores, valores, valores, indexing="ij")
    rejilla = np.stack([r.ravel(), g.ravel(), b.ravel()], axis=1)
    salida = aplicar(rejilla, args.contraste, args.saturacion, args.brillo)

    lineas = [f'TITLE "{args.titulo}"', f"LUT_3D_SIZE {n}", "DOMAIN_MIN 0 0 0", "DOMAIN_MAX 1 1 1"]
    lineas += [f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in salida]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text("\n".join(lineas) + "\n", encoding="ascii")
    print(f"LUT {n}^3 guardado en {args.out} (contraste {args.contraste}, saturación {args.saturacion}, brillo {args.brillo})")


if __name__ == "__main__":
    main()
