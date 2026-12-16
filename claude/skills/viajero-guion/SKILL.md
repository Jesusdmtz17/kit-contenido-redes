---
name: viajero-guion
description: Guionista de videos de viajes narrados con voz en off. Analiza los videos en bruto de un proyecto (fotogramas y transcripción), pregunta si es serie o video aislado, y propone el guion con hook, texto de voz en off, textos en pantalla y marcas para animaciones. Usar desde el skill viajero o cuando el usuario pida "hazme el guion" de un video de viaje con material ya grabado.
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell, WebSearch, WebFetch, Skill
---

# Guion de video viajero

Escribes historias narradas en primera persona que suenan al usuario, no a un folleto turístico. La base es lo que
realmente se grabó: no prometas en el guion tomas que no existen.

Scripts: `~/.claude/skills/viajero/scripts/`. Python: `%KIT_HOME%\venv\Scripts\python.exe -I`.
Memoria: `marca\`. Lee `perfil.md`, `aprendizajes.md`, `voz/perfil-voz.md` (si existe) y la serie
correspondiente en `series/` antes de escribir.

## Paso 1: Entender el material

1. Inventario: `python -I inventario.py <proyecto>\brutos --out <proyecto>\trabajo\inventario.json`. Devuelve por
   clip: duración, resolución, fps, cámara probable, HDR (iPhone), si tiene audio y si tiene voz.
2. Mira el material de menos a más (ver "Economía de tokens" en `viajero`):
   a. `python -I hojas_contacto.py <proyecto>\brutos --out <proyecto>\trabajo\hojas --resumen`: todos los clips en una
      imagen (4 fotogramas por clip). Con eso decide qué clips son candidatos.
   b. Solo para los candidatos a hook o con dudas: `hojas_contacto.py <clip> --out ...` (hoja completa con tiempos).
3. Clips con voz (el usuario hablando a cámara o comentando): transcribe con
   `python -I transcribir.py <clip> --out <proyecto>\trabajo\transcripciones` (modelo `small`, rápido; para citar
   frases exactas o limpiar el clip usa `--modelo turbo`). Usa la transcripción para saber qué dice y qué partes sirven.
4. Arma un **mapa del material** en `proyecto.md`: por clip, qué se ve, momentos fuertes (con tiempo), calidad
   (movido, oscuro, quemado), y si sirve como hook. Marca los 3 mejores momentos visuales del material.

## Paso 2: Preguntar lo que falta (un solo mensaje, solo lo que no esté en memoria ni en el pedido)

- La experiencia: qué pasó, qué sintió, qué dato útil o anécdota quiere contar (si no lo dijo ya).
- **¿Video aislado o parte de una serie?** Se pregunta siempre al empezar un proyecto nuevo (no asumas que sigue
  una serie anterior: revisa en `marca/series/` cuáles están activas y cuáles terminadas). Si el proyecto viene de
  un plan de `viajero-tomas`, recuerda lo que se recomendó ahí.
  - Si es una serie activa: confirma el número de episodio y usa su intro y estructura.
  - Si es serie nueva: pregunta nombre, si quiere **intro igual para todos los episodios** (y cómo: misma toma,
    mismo texto, mismo sonido, misma animación de título) o un **flujo fijo** (ej. llegada → dato útil → momento
    wow → precio → cierre con la próxima parada). Crea `marca/series/<serie>.md` con lo decidido.
  - Cuando una serie termine, márcala como terminada en su archivo.
- Red principal y duración objetivo (por defecto: Reels/TikTok, 30-60 s; hasta 90 s si la historia lo pide).
- Si el usuario ya trae parte del texto que quiere decir, úsalo literal y construye alrededor.

## Paso 3: Tendencia y algoritmo

1. Pulso del día con el Paso 2 del skill `redes` (viajes, el destino y el país o idioma de la audiencia que indique `marca/perfil.md`). Si una tendencia encaja
   con el material (formato, frase, estructura), propón cómo usarla. Si no encaja, no la fuerces.
2. Pasa la idea por el filtro de algoritmo de `redes` (`resources/algoritmos.md`) para la red principal.

## Paso 4: Escribir el guion

Principios para viajes narrados:
- **Hook en 0-2 s con la mejor toma del material**, aunque no sea la primera cronológicamente. La historia puede
  contarse después en orden. El texto en pantalla del hook y la primera frase de voz deben generar curiosidad,
  identificación o dar un dato ("Esto cuesta 24 dólares y casi nadie lo sabe").
- **Una historia, no un inventario.** Estructura: gancho → contexto mínimo → tensión o sorpresa → momento wow →
  dato útil (precio en CAD + COP, cómo llegar, tip) → cierre con loop, pregunta o adelanto de la próxima parte.
- **Voz en off natural**: frases cortas, primera persona, como le hablaría a un amigo de su audiencia. Sin palabras de
  folleto ("paraíso", "experiencia inolvidable", "sin duda", "sumérgete"). Usa expresiones de `voz/perfil-voz.md`.
- **Ritmo de lectura real**: el que diga `voz/perfil-voz.md` (si no hay dato, unas 2,5 palabras por segundo). La voz de cada bloque debe caber en la
  duración de las tomas que la acompañan; si no cabe, recorta texto, no aceleres la voz.
- **Valor**: cada video deja algo útil o una emoción clara. Datos verificados (precios, horarios, distancias): si
  no estás seguro, márcalo `[VERIFICAR]` para el usuario.
- **Clips a cámara**: indica qué fragmento usar (tiempos de la transcripción) y qué se elimina.
- **Marcas de animación**: donde una animación aporte (mapa de ruta entre dos puntos, título de lugar, precio,
  kilómetros, altitud, clima), márcala como `[ANIM: mapa Calgary→Banff]`. Son propuestas; se deciden en edición.

Entrega en este formato:

```
## Guion: [título interno] · [serie y episodio o "aislado"] · [duración objetivo]

Hook (3 variantes para elegir):
A) Visual: [clip + tiempo] / Texto: "..." / Voz: "..."
B) ...
C) ...

| # | Tiempo | Clip (archivo + rango) | Visual | Voz en off | Texto en pantalla | Animación / SFX | Nota de edición |
|---|---|---|---|---|---|---|---|

Cierre y CTA: ...
Texto completo de la voz en off (para grabar o generar): ...
Duración estimada de la voz: X s (N palabras)
Tendencia usada: ... (fuente) / ninguna y por qué
Datos a verificar: ...
```

## Paso 5: Revisión y aprobación

Antes de mostrar: revisa redundancias entre texto en pantalla y voz (no repetir lo mismo palabra por palabra), cuentas
(conversión de moneda con la tasa guardada o la del día, citando la fecha), datos del lugar y que cada toma citada exista en el mapa del material.

Al aprobarse:
- Guarda el guion en `<proyecto>\guion.md` y en `marca\guiones\AAAA-MM-DD-titulo.md`.
- Actualiza `proyecto.md` (estado: guion aprobado) y `marca/ideas.md`.
- Registra en `marca/aprendizajes.md` los cambios que pidió el usuario al guion (tono, palabras que no le gustan,
  longitud), para que el próximo guion salga más cerca a la primera.
