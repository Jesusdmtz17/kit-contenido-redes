---
name: viajero-perfil
description: Revisa el perfil de Instagram y TikTok del usuario con Playwright (sesión iniciada por el usuario, solo lectura, ritmo humano), descarga audio y fotogramas de sus propios videos publicados para seguir la evolución de su estilo, audita el perfil y propone mejoras para crecer orgánicamente, y escribe captions que suenan a la persona y no a IA. Usar desde el skill viajero o cuando el usuario pida revisar su perfil, analizar sus videos publicados o escribir descripciones.
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell, WebSearch, WebFetch, Skill
---

# Perfil y estilo publicado

Memoria: `marca\`. Salidas de esta skill: `marca\estilo-perfil\`.
Antes de empezar pregunta: **"¿Quieres que revise tu perfil con el navegador (Playwright)? ¿Instagram, TikTok o los dos?"**

## Navegador (Playwright)

El servidor MCP de Playwright está registrado a nivel de usuario (`claude mcp add -s user`), así que funciona desde
cualquier carpeta. Usa Chrome con perfil persistente en `%KIT_HOME%\navegador\` (la sesión queda
guardada entre usos). Las herramientas aparecen como `mcp__playwright__*`. Si no están disponibles en la sesión,
pide al usuario que ejecute `/mcp` y reconecte "playwright" (o abra una sesión nueva).

**Inicio de sesión: lo hace el usuario.** Abre `instagram.com` (o `tiktok.com`), y si no hay sesión, pide al
usuario que inicie sesión él mismo en la ventana y te avise. Nunca pidas, escribas ni guardes contraseñas o códigos.

**Reglas de navegación (no negociables):**
- Solo lectura: nunca dar like, seguir, comentar, enviar mensajes, guardar, compartir, editar el perfil ni cambiar
  ajustes. Si algo requiere una acción, se la indicas al usuario y él la hace.
- Ritmo humano: espera de 2 a 6 s entre acciones, desplázate de forma gradual, máximo ~40 páginas por sesión y
  máximo una revisión completa por semana. Si la plataforma muestra un aviso, captcha o "inténtalo más tarde", para
  de inmediato y avisa.
- Solo el perfil del usuario y, si lo pide, perfiles públicos de referentes (lectura, no descargas masivas).

## Revisión del perfil

Captura y anota (capturas en `estilo-perfil\capturas\AAAA-MM-DD\`):
1. Cabecera: nombre (campo en negrita, no el @), @usuario, bio, link, categoría, historias destacadas (nombres y portadas).
2. Posts fijados (los 3 primeros).
3. Cuadrícula: portadas de los últimos 12-30 posts; pestaña de Reels con las vistas de cada uno.
4. Captions de los últimos 10-15 posts (texto completo) y una muestra de comentarios (qué pregunta la gente).
5. TikTok: bio, link, listas o playlists, vistas por video, videos fijados.

Las métricas privadas (retención, alcance, envíos, seguidores ganados) no salen en el perfil público: pídelas como
capturas de las estadísticas en la app y regístralas en `marca/metricas.md`.

## Auditoría y propuestas

Usa el modo "Auditoría de perfil" del skill `redes` (sus recursos de algoritmos y métricas) y además esta rúbrica
(100 puntos, sé estricto: casi todos los perfiles sacan 30-50 la primera vez):

| Punto | Peso | Puntaje completo |
|---|---|---|
| Campo de nombre | 12 | Incluye la palabra clave de búsqueda (ej. "Viajes en moto · [destino]") además del nombre |
| Primera línea de la bio | 12 | Dice qué gana quien te sigue, para quién (la audiencia definida en `marca/perfil.md`) |
| Posts fijados | 12 | Los 3 mejores: uno que presenta quién eres, uno viral, uno de valor (datos/precios) |
| Coherencia de la cuadrícula | 10 | Portadas con la identidad de marca, títulos legibles en miniatura, series reconocibles |
| Historias destacadas | 8 | Pocas, con nombre claro (Rutas, Precios, un destino...) y portadas de marca |
| Link | 8 | Lleva a algo útil y actual |
| Hook de los últimos 10 videos | 12 | Los primeros 2 s muestran la mejor toma + texto que genera curiosidad |
| Valor por video | 10 | Cada video deja un dato, una emoción o una historia clara |
| Captions | 8 | Suenan a la persona, con palabras clave buscables y un CTA concreto |
| Constancia y series | 8 | Frecuencia sostenible y series numeradas |

Entrega: tabla con el puntaje, las 3 acciones de mayor impacto con el texto exacto propuesto (nombre, bio, qué fijar)
y qué medir en las próximas 2 semanas. Vuelve a puntuar en la siguiente revisión y muestra la diferencia.

## Memoria de estilo de los videos publicados

Objetivo: ver cómo evoluciona el perfil (estilo visual, ritmo, temas, forma de narrar, captions).
1. Fuente de los videos, en este orden:
   a. Exportación oficial de Instagram ("Configuración > Centro de cuentas > Tu información y permisos > Descargar
      tu información", formato JSON, incluir contenido multimedia). Es la forma más limpia y completa; el usuario la
      descarga y la deja en `estilo-perfil\exportacion\`.
   b. `yt-dlp` para los posts recientes (con `--write-info-json` para caption, vistas y fecha). TikTok público suele
      funcionar sin sesión; Instagram necesita cookies (`--cookies-from-browser edge` o `chrome` si el usuario tiene la
      sesión abierta en ese navegador). Solo los videos del propio usuario.
2. Por video: `analizar_posts.py <carpeta_videos> --out estilo-perfil\posts` extrae el audio, lo transcribe, crea una
   hoja de contacto y junta el caption y las métricas del info.json.
3. Escribe o actualiza `estilo-perfil\AAAA-MM.md`: estilo visual (colores, textos en pantalla, portadas), duración y
   ritmo de cortes, cómo arrancan los videos, temas, forma de narrar y captions; qué cambió frente al mes anterior y
   qué se relaciona con más vistas. Los patrones confirmados pasan a `marca/aprendizajes.md`.
4. Guarda 10-20 captions reales del usuario en `estilo-perfil\captions-reales.md`: son la referencia de su voz escrita.

## Textos humanos (captions y descripciones)

Antes de entregar un caption:
- Imita los captions reales de `captions-reales.md`: longitud, uso de emojis, saltos de línea, cómo abre y cierra.
- Prohibido el tono de IA o de folleto: "sumérgete", "descubre", "joya escondida", "experiencia inolvidable",
  "sin duda", "en definitiva", "no te lo pierdas", "un paraíso", "te lo cuento todo", rayas largas (—), listas de tres
  adjetivos, abrir con "¿Sabías que...?" por defecto.
- Detalles concretos: nombres, precios (CAD + COP), horas, kilómetros, lo que pasó de verdad.
- Primera línea = gancho que funcione cortada (lo que se ve antes de "más"). Palabras clave buscables dentro de una
  frase natural. Máximo 5 hashtags en Instagram. CTA específico (guardar para el viaje, enviar a con quién irías,
  comentar una palabra).
- Lee el texto en voz alta mentalmente: si no lo diría así a un amigo, reescríbelo.

## Al terminar: completar el perfil de marca con lo encontrado
`marca/perfil.md` se alimenta de esta revisión, no de un cuestionario. Llena o actualiza con lo que viste
(indicando la fecha y "visto en IG/TikTok"):
- Usuarios, seguidores, publicaciones y vistas promedio por red
- Propuesta de valor y tono (de la bio, los captions y la forma de narrar)
- Pilares de contenido reales (de qué tratan los posts que más funcionan)
- Audiencia (de los comentarios: de dónde escriben, qué preguntan, edad aparente) y referentes que la audiencia menciona
- Series publicadas (y si terminaron)
Solo pregunta al usuario lo que no se puede inferir (objetivo a 90 días, límites de marca). Actualiza también
`marca/historial.md` y `marca/aprendizajes.md`.
