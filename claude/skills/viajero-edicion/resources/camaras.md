# Perfiles de cámara

El inventario (`inventario.py`) detecta la cámara por los metadatos (marca/modelo, encoder) y la resolución. Si la
detección falla, pregunta al usuario. Estos perfiles son el punto de partida: la corrección final sale de la medición
de `color.py`. Cuando el usuario apruebe una corrección recurrente para una cámara, anótala aquí en "Ajuste aprobado".

| Cámara | Cómo llega | Riesgos | Base de corrección | Ajuste aprobado |
|---|---|---|---|---|
| Insta360 X4 Air (exportado de Insta360 Studio/app) | MP4 H.264/H.265 ya reencuadrado (plano), 8-bit, normalmente 9:16 o 16:9 según la exportación | Si se exportó en perfil plano/Log se ve gris y sin contraste. Las costuras del 360 pueden verse en los bordes. | Si `color.py` mide contraste y saturación muy bajos, pregunta si se grabó en Log y pide el LUT de conversión de Insta360 (guardar en `marca\luts\`) | — |
| Akaso (acción) | MP4 H.264, 16:9 (4K/2.7K/1080p), a veces 60 fps | Colores muy saturados, nitidez artificial, tendencia azul/fría, distorsión de ojo de pez | Bajar la saturación ligeramente, calentar el balance según la medición. Corrección de lente opcional (`lenscorrection`) solo si las líneas rectas molestan | — |
| iPhone | MOV/MP4 HEVC, HDR HLG (Dolby Vision) por defecto, fps variable, rotación por metadatos | Sin tone-mapping se ve lavado. El fps variable desincroniza el audio. | Tone-mapping HDR→SDR + fps constante (abajo) | — |

## Filtros FFmpeg de referencia

Tone-mapping HDR (HLG/PQ) a SDR BT.709 (usar cuando el inventario marque `hdr: true`):
```
zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p
```
Si el resultado queda oscuro, prueba `npl=203`. Muestra la comparación al usuario la primera vez y anota en "Ajuste
aprobado" la variante que elija.

fps constante: `-vf fps=30` (o `-r 30` con `-fps_mode cfr`).

Vertical a partir de 16:9 (recorte centrado):
```
crop=ih*9/16:ih,scale=1080:1920:flags=lanczos
```

Vertical con fondo desenfocado del mismo clip:
```
[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:2[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2
```

Corrección de color sugerida por `color.py` (ejemplo):
```
eq=brightness=0.02:contrast=1.05:saturation=0.92,colorbalance=rs=0.03:bs=-0.04
```

LUT de marca: `lut3d=file='marca/luts/marca.cube'` (escapa los dos puntos de la unidad en Windows).
