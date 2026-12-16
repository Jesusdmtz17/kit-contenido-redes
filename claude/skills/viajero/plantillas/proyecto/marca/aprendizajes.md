# Aprendizajes (con evidencia)

Reglas por defecto del kit, aprendidas en proyectos reales. Ajústalas con tus preferencias: cada corrección que hagas
a Claude se anota aquí para no repetir el error.

## Contenido
- Patrón que suele funcionar en TikTok/Instagram: recomendación o plan concreto + lugar que la audiencia reconoce o
  querría conocer. El "así fue mi día" rinde menos. Valida con tus propias métricas en `metricas.md`.
- Las partes finales de una serie caen: cada episodio necesita su propio gancho.
- Hashtags y palabras clave en el idioma de la audiencia, no en otro.

## Guion y tono
- No afirmar cosas absolutas que alguien pueda desmentir: suavizar con la propia opinión ("al menos no que yo conozca").
- Precios: verificarlos en la página OFICIAL; si la web oficial no publica un precio, va sin precio ("se paga aparte")
  en vez de un valor de un revendedor. Indicar qué incluye cada precio. Conversión de moneda: reutilizar la misma tasa
  del video anterior con la fecha y escribir "aprox."; no buscar una tasa nueva por video salvo que se pida.
- Horarios o precios alternativos se presentan como "otra opción" comparada con el plan principal, no como "tip".
- Presupuestos: un solo escenario concreto (el que se vivió); lo que depende de cada quien va como adicional sin valor.
- La persona suele adaptar el guion a su forma de hablar al grabar: sincroniza cortes, tarjetas y subtítulos con la
  transcripción real de la voz, no con el guion.
- Clips donde habla a cámara: déjalos tal cual, con su audio; la voz en off va solo sobre las tomas del lugar.

## Edición
- Subtítulos sin borde negro, con sombra suave; dentro de la zona segura; nunca sobre las caras.
- Las tarjetas de datos duran solo mientras se dice esa frase; texto secundario en la misma fuente de los subtítulos.
- Entradas de texto rápidas (~0,2 s) con un pequeño rebote.
- Sin audio de cámara debajo de la voz en off (solo el de los clips donde habla). Sin normalizador dinámico ni
  reducción de ruido sobre la voz (suena saturada): ganancia fija por pista + compresor suave + mezcla a -14 LUFS.
- Voz en off seguida, sin silencios entre frases (recortar el silencio inicial y dejar ~0,1 s al final).
- No proponer recortar la voz de la persona para cumplir una duración: recortar primero tomas.
- Música: renders sin música; la persona agrega el audio de la biblioteca de la red al publicar.
- Portadas: la persona puede traer su propia foto; recortar a 9:16, quitar personas sobrantes y mantener el título en
  el estilo de marca.
- Carruseles: poco texto por imagen; lo largo va al caption.

## Flujo
- **Nunca hacer el render final hasta que la persona apruebe explícitamente el borrador.** Un "procede con..." o "un
  último ajuste" es una corrección, no la aprobación. Todas las correcciones de una ronda van juntas en un borrador nuevo.
- Borradores livianos: ~450x800, CRF 28, audio AAC 128k (unos pocos MB).
- Economía de tokens: repartir el trabajo por modelo (skill `distribuidor`).
