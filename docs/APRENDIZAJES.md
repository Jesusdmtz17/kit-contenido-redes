# Lo que aprendimos construyendo el kit

Lecciones técnicas y de flujo ya incorporadas en los skills. Sirven para entender por qué el kit hace las cosas así y
para no repetir errores si lo modificas.

## Técnicas

- **Transcripción local por FFmpeg.** El filtro `whisper` de FFmpeg (whisper.cpp) con modelos `ggml-small` (rápido) y
  `ggml-turbo` (preciso, para cortes y subtítulos) da tiempos por palabra sin librerías con DLL. `faster-whisper`/PyAV
  fue bloqueado por **Smart App Control** de Windows 11. Sin GPU, `turbo` tarda ~2x la duración del audio.
- **Whisper deja comillas sin escapar** en su JSON de salida: `transcribir.py` recupera esas líneas con una expresión
  regular en vez de descartarlas.
- **Gráficos sobre video: componer en Python, no con `overlay`.** Unir gráficos con el filtro `overlay` leyendo un pipe
  de Python perdió cuadros al final del video. `montar_reel.py` compone cada cuadro con Pillow y verifica que el número
  de cuadros escritos sea el esperado.
- **iPhone HDR (HLG/Dolby Vision) necesita tone-mapping a SDR**; si no, el clip se ve lavado junto a los demás. Y su
  fps variable desincroniza el audio: normalizar a fps constante.
- **Igualar cámaras midiendo, no adivinando.** `color.py medir` calcula luminancia, contraste, saturación y balance RGB
  por clip; `corregir` propone un filtro hacia un clip de referencia y `comparar` genera un antes/después para que la
  persona apruebe.
- **LUT de marca** a partir de un filtro simple (contraste, saturación, brillo): `crear_lut.py`. Mismo look en fotos de
  carrusel y en video.
- **Fuentes: verifica los glifos.** Una fuente sin `¿`, `≈` o tildes dibuja un cuadro vacío. `montar_reel.py` aborta
  con un mensaje claro si falta algún carácter.
- **Audio de la voz:** nada de `loudnorm` dinámico ni reducción de ruido agresiva sobre la voz (suena saturada).
  Ganancia fija por pista (objetivo -17 LUFS), compresor suave, mezcla y ajuste final a -14 LUFS con limitador. Al pasar
  de mono a estéreo se suman 3 LU: compensarlo.
- **Subtítulos legibles:** sin borde negro; sombra suave difuminada en el color oscuro de la marca; centro en y≈1350
  de 1920 para no tapar caras y por encima de la interfaz de TikTok/Instagram; máximo 2 líneas; entrada rápida con un
  pequeño rebote (~0,2 s).
- **Sincroniza con la voz real, no con el guion.** Quien narra cambia frases al grabar; los cortes, tarjetas y
  subtítulos se calculan desde la transcripción de lo que realmente se dijo.
- **Windows:** la política de ejecución bloquea `.ps1` (usar `-ExecutionPolicy Bypass -File`); los `.ps1` con acentos
  se guardan en UTF-8 con BOM; FFmpeg recién instalado no está en el PATH de la sesión; `claude` puede no estar en el
  PATH si solo existe la extensión de VS Code.

## De flujo

- **Borrador antes del render final, siempre.** Borrador liviano (~450x800, CRF 28, AAC 128k: pocos MB). Las
  correcciones de una ronda se juntan en un solo borrador nuevo. Solo una aprobación explícita ("apruebo el borrador")
  autoriza el render final; "procede con..." o "un último ajuste" son correcciones. Un render final en CPU tarda minutos y gasta tokens.
- **Una sesión por etapa, el estado en archivos.** `proyecto.md` guarda decisiones, mapa del material y estado; al
  retomar se lee solo eso. Evita releer conversaciones y fotogramas ya descritos.
- **De menos a más con las imágenes:** una hoja de contacto con todos los clips (`hojas_contacto.py --resumen`) antes
  de hojas completas por clip. Lee las transcripciones `.txt`, nunca los `.json`.
- **Playwright sin snapshots completos en la conversación:** extraer solo los datos con `browser_evaluate`.
- **Memoria de marca viva:** cada corrección de la persona es un aprendizaje y se anota en `marca/aprendizajes.md` el
  mismo día.
- **Verificar datos antes de mostrar:** precios en la página oficial (si no están publicados, "se paga aparte"),
  conversiones de moneda con la misma tasa y fecha en todo el proyecto, y datos del lugar.
- **Honestidad con las herramientas de IA de voz:** la voz clonada local probada (Chatterbox) no igualó el acento de
  una hablante latinoamericana; la recomendación es voz real para la narración y la clonada solo para correcciones.
  Si publicas voz sintética, etiqueta el contenido como generado con IA en la red.
- **Derechos de autor:** nunca incrustar música comercial. Se entrega el render sin música y la persona agrega el audio
  de la biblioteca de la red al publicar, o se usa música libre con licencia registrada en `marca/musica/licencias.md`.
- **Reparto de modelos:** ver [DISTRIBUIDOR.md](DISTRIBUIDOR.md).
