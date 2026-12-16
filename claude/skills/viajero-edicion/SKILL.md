---
name: viajero-edicion
description: Editor de videos de viajes narrados. A partir del guion aprobado normaliza clips de varias cámaras (Insta360 reencuadrado, Akaso, iPhone HDR), iguala colores entre cámaras, limpia los clips donde el usuario habla a cámara, monta con voz en off y música sin problemas de derechos, propone y crea animaciones (mapas de ruta, títulos de lugar, precios, datos) con HyperFrames en la identidad de marca, agrega subtítulos y exporta por red social. Usar desde el skill viajero o cuando el usuario pida editar, montar o exportar un video de viaje.
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell, Skill
---

# Edición de video viajero

Scripts: `~/.claude/skills/viajero/scripts/`. Python: `%KIT_HOME%\venv\Scripts\python.exe -I`.
Referencias de esta skill: `resources/camaras.md` (perfiles de cámara y filtros FFmpeg) y `resources/audio-y-musica.md`.
En **modo edición directa** (ver `viajero`) no hay marca: usa la fuente base y colores neutros de los scripts, no
busques `marca\` y no preguntes por identidad. En modo Marca, identidad visual obligatoria: `marca\identidad-visual.md` (y `marca\identidad.json` para los scripts). Preferencias
de edición aprendidas: sección Edición de `marca\aprendizajes.md` (léela antes de empezar). Las rutas `marca\`,
`brutos\`, `audios\`, `trabajo\` y `salida\` son relativas a la carpeta del proyecto (directorio de trabajo).
Motor de montaje reutilizable: `scripts/montar_reel.py` (ver "Etapa 4b").

Requisitos previos: `<proyecto>\guion.md` aprobado, voz en off en `<proyecto>\audios\` (real o generada) y el
inventario de `trabajo\inventario.json` (si no existe, ejecuta `inventario.py`).

Los originales de `brutos\` nunca se modifican. Todo intermedio va a `trabajo\`.

## Etapa 1: Normalizar clips

Para cada clip que use el guion (solo el rango usado + 1 s de margen por lado):
1. Lee su perfil en `resources/camaras.md` según la cámara detectada en el inventario.
2. Genera `trabajo\norm\NN_nombre.mp4` con: resolución del proyecto (9:16 1080x1920 por defecto), fps constante
   (30, o 60 si hay cámara lenta planeada), SDR BT.709 8-bit yuv420p, H.264 CRF 18.
   - iPhone HDR (HLG / Dolby Vision): tone-mapping a SDR obligatorio (filtro en `camaras.md`). Si se omite, el
     clip se ve lavado y gris al lado de los demás.
   - Clip horizontal (Akaso 16:9) en proyecto vertical: pregunta una vez por proyecto: recorte centrado (pierde
     ancho), recorte siguiendo el sujeto, o encuadre sobre fondo desenfocado del mismo clip.
3. Audio de cámara: conserva una pista aparte (`trabajo\norm\NN_nombre.wav`) por si sirve como ambiente.

## Etapa 2: Igualar color entre cámaras

Objetivo: que no se note el cambio de cámara. Primero se miden los clips y luego se corrige; no se adivina.
1. `python -I color.py medir trabajo\norm --out trabajo\color.json`: mide por clip la luminancia media, el
   contraste, la saturación y el balance R/G/B (sobre fotogramas muestreados).
2. Clip de referencia: el que más se use en el guion (normalmente Insta360) o el que diga el usuario.
3. `python -I color.py corregir trabajo\color.json --ref <clip_ref>` propone por clip un filtro FFmpeg (`eq` +
   `colorbalance`) que acerca sus valores a la referencia. Aplica el perfil base de la cámara antes de esta corrección.
4. Look de marca: aplica `marca\luts\marca.cube` después de igualar (`lut3d`); `marca-luminoso.cube`
   para tomas oscuras o con mucho texto encima (ver "Look de color" en `identidad-visual.md`). Estilo de marca:
   filtros sutiles, nada surrealista.
5. `python -I color.py comparar ...` genera una imagen antes/después de un fotograma por clip. **Muéstrala al usuario
   y espera su aprobación** antes de seguir. Guarda en `aprendizajes.md` lo que corrija ("Akaso siempre más cálido", etc.).

## Etapa 3: Limpiar los clips a cámara

Solo para clips donde el usuario habla:
1. Transcripción con palabras y tiempos: `transcribir.py --modelo turbo` (los cortes necesitan tiempos precisos).
2. `python -I silencios.py <clip> --transcripcion <json> --out trabajo\cortes\NN.json` propone los segmentos a
   conservar: quita silencios largos (> 0,6 s, dejando 0,12 s de aire), muletillas aisladas ("eh", "este") y
   repeticiones.
3. Revisa las repeticiones con la transcripción: si una frase se dijo dos veces, conserva la última toma completa.
4. Presenta el plan de cortes (texto que queda / texto que sale) y **espera aprobación** antes de cortar.
5. Corta en los límites de palabra con un fundido de audio de 30 ms en cada unión.

## Etapa 4: Montaje base (FFmpeg)

1. Según la tabla del guion, arma la lista de cortes: clip normalizado y corregido, rango, duración.
2. Ajusta las duraciones a la voz en off: cada bloque de imagen dura lo que dura su frase (± 0,3 s). Si falta
   imagen, alarga con la toma más estable o ralentiza (máx. 0,8x) y avisa; nunca congeles el cuadro sin preguntar.
3. Ritmo para viajes: tomas de paisaje 2-4 s; en moto, tomas en movimiento de 1,5-3 s; cambio de plano o de
   ángulo como máximo cada 3-4 s en los primeros 10 s del video.
4. Transiciones: cortes secos por defecto; las de movimiento (whip pan, zoom de entrada) solo donde el movimiento
   de las tomas las justifique. Revisa las preferencias en `aprendizajes.md`.
5. Exporta `trabajo\montaje.mp4` (solo imagen, sin textos).

## Etapa 4b: Motor de montaje reutilizable

`scripts/montar_reel.py` automatiza las etapas 1, 4, 5 y 7 a partir de un `montaje.json` en `trabajo\`:
```
python -I montar_reel.py trabajo\montaje.json            # borrador liviano 450x800
python -I montar_reel.py trabajo\montaje.json --final    # render final (solo con borrador aprobado)
python -I montar_reel.py trabajo\montaje.json --solo 2,3 # regenera solo esos segmentos
```
`montaje.json` define segmentos (`archivo`, `inicio`, `duracion`, `velocidad`), pistas de voz (`archivo`,
`inicio` en la línea de tiempo, `transcripcion`), el LUT y la salida. Lee colores y fuentes de `marca\identidad.json`.
Mezcla sin normalizador dinámico (ganancia fija por pista), dibuja los subtítulos cuadro a cuadro en Python y
comprueba que el número de cuadros del render coincida. Ejemplo completo: `scripts/ejemplo_montaje.json`.

## Etapa 5: Audio

Sigue `resources/audio-y-musica.md`: voz en off limpia y normalizada, ambiente de cámara bajo donde aporte, música
sin derechos (o ninguna si se añadirá un audio en tendencia en la app) bajando automáticamente bajo la voz, y
mezcla final a -14 LUFS. Resultado: `trabajo\mezcla.wav`.

## Etapa 6: Animaciones y gráficos (HyperFrames)

1. Junta las marcas `[ANIM: ...]` del guion y agrega tus propuestas viendo el montaje. Ofrece al usuario una lista
   corta con tiempo y por qué, por ejemplo:
   - Mapa animado de ruta (punto A → punto B, línea que se dibuja) al iniciar un trayecto en moto
   - Título de lugar con la identidad de marca: icono SVG de pin (sin emojis) + nombre en la fuente de títulos + etiqueta de color secundario
   - Precio: moneda local grande en el color principal + equivalente en la moneda de la audiencia, más pequeño
   - Contador de kilómetros, altitud o temperatura
   - Sticky note Crema con "TIP" u "OJO"
   - Intro de la serie (si existe en `marca/series/`)
   Pregunta cuáles quiere, si hay cortes específicos donde las quiere y deja que agregue otras.
2. Construye la composición con HyperFrames: invoca el skill `hyperframes` para las reglas de composición y render,
   y el catálogo de bloques (`hyperframes-registry`) para mapas y transiciones. Si esas skills no aparecen, pide al
   usuario que las instale él mismo (es software de terceros) con:
   `npx skills add heygen-com/hyperframes -g -y -a claude-code -s hyperframes -s hyperframes-cli -s hyperframes-registry -s media-use --copy`
   - Fondo: `trabajo\montaje.mp4`. Audio: `trabajo\mezcla.wav`.
   - Fuentes y colores solo de `identidad-visual.md`. Respeta la zona segura de 9:16.
   - Plantillas reutilizables (intro de serie, título de lugar, precio, tip) en `marca\plantillas\`: si ya
     existen, reutilízalas; si creas una nueva y el usuario la aprueba, guárdala ahí.
3. Para los mapas, toma las coordenadas de los GPS del inventario si existen; si no, geocodifica los lugares que
   nombra el guion. Confirma la ruta con el usuario.

## Etapa 7: Subtítulos

1. Transcribe la voz final con tiempos por palabra: `transcribir.py <voz> --out ... --modelo turbo` (más preciso;
   tarda ~2x la duración del audio en este equipo).
2. Corrige la transcripción contra el texto del guion (nombres de lugares, precios, ortografía).
3. Estilo: el de `identidad-visual.md` (fuente y color de subtítulos), 2 líneas como máximo, sombra suave difuminada en
   vez de borde negro, centrados en el tercio inferior por encima de la zona segura (centro en y≈1350 de 1920; nunca
   por debajo de ~1430). Nunca tapan caras ni otros gráficos. Sincroniza SIEMPRE con la transcripción de la voz real
   (quien narra suele cambiar el guion al grabar), no con el texto del guion.

## Etapa 8: Borrador y revisión

1. Render de borrador liviano (~450x800, CRF 28, audio AAC 128k; unos pocos MB) en `trabajo\borrador.mp4`. Regla aprendida: borradores lo más livianos posible, sin perder legibilidad de subtítulos (540x960 de 21 MB y 720x1280 de 38 MB resultaron pesados).
2. **Revísalo tú antes de mostrarlo**: `hojas_contacto.py` sobre el borrador para ver cada corte; verifica la zona
   segura, que el texto no tape caras, que no haya cortes bruscos o fotogramas negros, que la voz y la imagen coincidan,
   y la ortografía.
3. Entrégalo al usuario con una lista de lo que contiene. Aplica sus cambios y registra en `aprendizajes.md` las
   preferencias que revelen.

## Etapa 9: Render final por red

**Regla: no hagas el render final hasta que apruebe explícitamente el borrador.** Aplica
todas las correcciones sobre borradores (una ronda = un borrador nuevo con todos los cambios juntos). Un "procede
con..." o "un último ajuste" es una corrección, no la aprobación. Si hay duda, pregunta: "¿Apruebas este borrador
para hacer el render final?".

Pregunta para qué redes (o usa las de `proyecto.md`):

| Red | Medida | Notas |
|---|---|---|
| Reels / TikTok / Shorts | 1080x1920, 30 fps, H.264 alto perfil, ~16 Mbps, AAC 320k | Principal |
| Feed Instagram | 1080x1350 | Reencuadrar el 9:16; mover textos a su zona segura |
| YouTube | 1920x1080 | Solo si el material lo permite (360 reencuadrado en 16:9) |

Siempre entrega en `salida\`:
- `AAAA-MM-DD_titulo_9x16.mp4` (con la música sin derechos, si se usó)
- `AAAA-MM-DD_titulo_9x16_sin-musica.mp4` (voz + ambiente, para añadir un audio en tendencia en la app)
- `AAAA-MM-DD_titulo_portada.png` (1080x1920, fotograma más fuerte + título en estilo de marca dentro de la zona segura)

Los carruseles se arman con `scripts/carrusel.py` (ver su cabecera). Después vuelve al skill `viajero` (paso 5: publicación con `redes`).
