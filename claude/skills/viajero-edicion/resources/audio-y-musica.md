# Audio y música

## Voz en off
1. Voz real del micrófono Insta360 (va dentro del casco: el viento no es problema) o generada con `viajero-voz`.
2. Limpieza suave: `highpass=f=80,afftdn=nf=-25` solo si se oye ruido de fondo; no la proceses de más.
3. Compresión ligera: `acompressor=threshold=-18dB:ratio=3:attack=5:release=100`.
4. Silencios largos entre frases: recórtalos a máximo 0,4 s, salvo pausas dramáticas marcadas en el guion.

## Ambiente de cámara
Úsalo bajo la voz (aprox. -20 dB respecto a la voz) donde aporte sensación de lugar: motor al arrancar, agua,
viento suave, ciudad. En los momentos sin voz puede subir. Fundidos de 30 ms en cada corte.

## Música: siempre sin derechos de autor (regla del kit para cuentas de creador)

Regla: toda música incrustada es libre de derechos o con licencia. Lo de abajo detalla cómo cumplirla.
- **Nunca incrustes música comercial** (canciones de artistas, audios en tendencia descargados) en el archivo
  exportado: puede silenciarse, bloquearse o restar alcance, y no se puede reutilizar en TikTok o YouTube.
- Si la idea usa un **audio en tendencia**, se entrega la versión `sin-musica` y el usuario añade el audio desde la
  app al publicar. Dile en qué segundo debe empezar el audio y a qué volumen dejarlo frente a la voz (ej. 10-15 %).
- Música incrustada solo si es libre de derechos o con licencia del usuario, guardada en `marca\musica\`
  con su licencia registrada en `marca\musica\licencias.md` (pista, fuente, tipo de licencia, si exige
  atribución, fecha). Fuentes gratuitas habituales: YouTube Audio Library, Pixabay Music, Free Music Archive (revisar
  la licencia de cada pista). De pago: Epidemic Sound, Artlist.
- Si no hay pista adecuada en la biblioteca, propón el estilo (tempo, ánimo) y deja que el usuario elija.

## Mezcla
- Ducking (la música baja sola cuando hay voz):
  ```
  [musica][voz]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[musica_baja]
  ```
  luego `amix` de voz + música baja + ambiente.
- Música sin voz: aprox. -18 LUFS; bajo la voz: queda entre -26 y -30 LUFS.
- Normalización final: `loudnorm=I=-14:TP=-1.0:LRA=11` (dos pasadas para mayor precisión).
- Exporta `trabajo\mezcla.wav` (48 kHz) y `trabajo\mezcla_sin-musica.wav`.
