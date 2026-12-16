# Identidad visual de la marca

Referencia obligatoria para todo gráfico, título, subtítulo, portada o animación. No inventar colores ni fuentes nuevas
sin preguntar. Los scripts leen los mismos valores de `identidad.json` (manténlos iguales).

## Paleta (ejemplo: reemplázala por la tuya)
| Nombre | Hex | Uso |
|---|---|---|
| principal | `#FFE373` | Color principal: títulos, precios y subtítulos |
| secundario | `#5A2D12` | Etiquetas inclinadas y texto de notas/tips |
| acento | `#F2A33A` | Acento cálido (advertencias, "OJO") |
| claro | `#FFF6DC` | Textos suaves sobre oscuro, fondo de notas |
| oscuro | `#15110D` | Degradados y sombras |
| blanco | `#FFFFFF` | Textos secundarios |

Anota las combinaciones prohibidas (ej. amarillo sobre crema: no se lee).

## Tipografías (ejemplo: reemplázalas por las tuyas)
| Uso | Fuente | Archivo en `fuentes/` | Licencia |
|---|---|---|---|
| Títulos y precios | | | |
| Subtítulos y texto secundario | | | |

Verifica que la fuente tenga los caracteres que usas (¿, ñ, tildes, ≈, $). `montar_reel.py` avisa si falta alguno.

## Estilo
- Imagen o video a pantalla completa con degradado oscuro; filtros sutiles, nada surrealista.
- Sin emojis en los diseños: iconos dibujados (SVG).
- Precios: moneda local grande + equivalente en la moneda de la audiencia más pequeño, indicando qué incluye el precio.
- Subtítulos de video (valores por defecto del kit, probados): fuente de subtítulos en el color principal, **sin borde
  negro**, con sombra suave difuminada en el color oscuro; centrados, centro en y≈1352 de 1920 (no tapan caras), máximo
  2 líneas; entrada animada que sube con un pequeño rebote (~0,2 s).
- Tarjetas de datos: entran completas, a la vez que el subtítulo que las menciona, y salen cuando termina esa frase.

## Look de color (LUT)
`luts/marca.cube` se genera con `viajero/scripts/crear_lut.py` a partir de un filtro simple (ejemplo sutil):
`python -I crear_lut.py --contraste 1.06 --saturacion 1.06 --brillo 0.98 --out marca/luts/marca.cube`
Regístralo en `identidad.json` (`"lut"`) y en `montaje.json` (`"lut"`). Usa una variante más luminosa para tomas oscuras.

## Medidas y zonas seguras
| Formato | Medida | Zona segura (px) |
|---|---|---|
| Reels / TikTok / Shorts (video) | 1080x1920 (9:16) | arriba 220, abajo 600, izquierda 100, derecha 180 (columna de botones) |
| Carrusel Instagram | 1080x1440 (3:4) | 120 arriba/abajo, 100 lados |
| TikTok modo foto | 1080x1920 | 200 arriba, ~600 abajo, 100 izq, 150 der |
| Feed Instagram video | 1080x1350 (4:5) | 100 por lado |
| YouTube | 1920x1080 (16:9) | 5 % por lado |

Los subtítulos y textos importantes de video van en el tercio central-inferior, nunca por debajo de la zona segura.
