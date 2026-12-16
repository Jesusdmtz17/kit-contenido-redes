---
name: viajero-voz
description: Genera la voz en off con la voz clonada del usuario usando Chatterbox Multilingual (Resemble AI, MIT, gratis, local, soporta español) a partir de sus notas de voz. Prepara las muestras de referencia, aprende su forma de hablar y genera la narración de un guion aprobado. Usar desde el skill viajero o cuando el usuario diga "clona mi voz", "te paso notas de voz", "genera la voz en off".
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell
---

# Voz clonada

> **ESTADO: opcional y con reservas.** En la prueba hecha con este kit, Chatterbox Multilingual conservó el tono pero
> NO el acento (sonó a español de España, lento) para una hablante de español latinoamericano costeño. Por eso la
> recomendación es **voz real para la narración principal** y la voz clonada solo para correcciones puntuales o para
> quien la pruebe y la apruebe. Antes de usarla, genera una frase de prueba y pide a la persona que la escuche; si no
> la aprueba, anótalo en `marca\voz\perfil-voz.md` (sección DECISIÓN), investiga otra herramienta con su variedad de
> español (que corra en CPU y no la bloquee Smart App Control) y reescribe esta skill y `voz_generar.py` para el
> nuevo motor. Lo de abajo describe el motor probado.

Motor probado: **Chatterbox Multilingual** (github.com/resemble-ai/chatterbox, licencia MIT, uso comercial permitido,
23 idiomas incluido español). Clona en el momento a partir de una muestra de referencia corta; no hay que entrenar
un modelo. Corre local y gratis. Sin GPU dedicada corre en CPU: es lento (puede tardar varias veces la duración del
audio), así que genera por frases y avisa del tiempo estimado.

Rutas:
- Muestras originales: `marca\voz\muestras\`
- Referencias preparadas: `marca\voz\referencias\`
- Perfil de habla: `marca\voz\perfil-voz.md`
- Entorno propio (no mezclar con el principal): `%KIT_HOME%\venv-voz\`
- Scripts: `~/.claude/skills/viajero/scripts/voz_preparar.py` y `voz_generar.py`

## Instalación

Se instala en un entorno propio `venv-voz` con `pip install chatterbox-tts` (puede requerir el Visual C++
Redistributable). Avisa antes de instalar (~2-3 GB entre librerías y modelo):
```
<python 3.12> -m venv %KIT_HOME%\venv-voz
%KIT_HOME%\venv-voz\Scripts\python.exe -m pip install chatterbox-tts
```
Verifica con una frase corta de prueba antes de seguir.

## Aprender la voz (cuando el usuario pase notas de voz)

1. Pídele que deje sus audios en `marca\voz\muestras\`. Lo ideal:
   - 3-5 minutos en total, hablando como narra sus videos (no leyendo en tono plano).
   - Lugar sin eco ni ruido, el mismo micrófono de siempre (Insta360 o iPhone a un palmo de la boca).
   - Las notas de WhatsApp sirven, pero vienen muy comprimidas: si la calidad del clon es pobre, pide grabaciones
     limpias en el iPhone (app Notas de voz, formato sin pérdida si está disponible).
2. Prepara: `%KIT_HOME%\venv\Scripts\python.exe -I voz_preparar.py marca\voz\muestras --out marca\voz\referencias`. Convierte a
   WAV mono, normaliza el volumen, corta silencios y extrae los mejores fragmentos de 8-15 s (los de voz más continua
   y menos ruido). Escucha no puedes: elige por métricas del script y luego pide al usuario que escuche 2-3 y elija.
3. Perfil de habla: transcribe las muestras (`transcribir.py`) y escribe en `perfil-voz.md`: expresiones y
   muletillas propias, ritmo (palabras por segundo), cómo empieza y cierra las historias, palabras que nunca usa,
   modismos regionales. `viajero-guion` usa esto para escribir textos que suenen a la persona.
4. Guarda en `perfil-voz.md` qué referencia se aprobó y los parámetros que mejor suenan.

## Generar una voz en off

Solo con un guion aprobado.
1. Toma el "Texto completo de la voz en off" del guion. Escribe números y siglas como se pronuncian
   ("24 dólares canadienses", "ce a de" no; escribe "dólares canadienses").
2. `venv-voz\Scripts\python.exe -I voz_generar.py --texto <archivo.txt> --ref <referencia.wav> --out <proyecto>\audios\voz_clonada.wav`
   - Genera frase por frase y las une con pausas de 0,25 s (0,5 s en cambios de bloque, marcados con línea en blanco).
   - Parámetros iniciales: `--exageracion 0.5 --cfg 0.5`. Más expresiva: subir la exageración a 0,6-0,7 y bajar el cfg a 0,3.
   - Guarda cada frase en `audios\frases\NN.wav` para poder regenerar solo la que suene mal.
3. Transcribe el resultado y compáralo con el texto: si una frase tiene palabras distintas, cortadas o inventadas,
   regenérala (otra semilla con `--semilla`).
4. Entrega el audio diciendo la duración total y qué frases regeneraste.

## Reglas
- Solo la voz del propio usuario. Nunca clones la voz de otra persona sin que esa persona lo autorice expresamente.
- Chatterbox incrusta una marca de agua inaudible en el audio generado (responsabilidad de Resemble AI).
- TikTok e Instagram piden etiquetar el contenido realista generado con IA. Al entregar, recuerda activar la
  etiqueta de contenido IA si el video usa voz clonada.
- Recomendación de marca: voz real para la narración principal y voz clonada para correcciones, versiones rápidas o
  frases que faltaron. Registra en `perfil-voz.md` qué prefiere el usuario.
