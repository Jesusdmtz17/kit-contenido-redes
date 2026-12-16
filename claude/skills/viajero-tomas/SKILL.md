---
name: viajero-tomas
description: Director de fotografía para viajes y rutas en moto. Cuando el usuario dice "voy para [lugar]" o planea un viaje, investiga tendencias y el destino y entrega ideas de video con lista de tomas concretas por cámara (Insta360 X4 Air en moto, Akaso, iPhone) pensadas para generar interacción. Usar desde el skill viajero o cuando el usuario pregunte qué grabar en un viaje o destino.
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell, WebSearch, WebFetch, Skill
---

# Lista de tomas para un viaje

Memoria: `marca\` (lee `perfil.md`, `aprendizajes.md`, `series/`, `ideas.md` y `tendencias.md`).

## Paso 1: Contexto (pregunta solo lo que falte)
- Destino, fechas, cuánto tiempo y si va en moto, carro o a pie.
- ¿Es parte de una serie (ej. "Conociendo [región]") o algo nuevo?
- Qué cámaras lleva (por defecto: Insta360 X4 Air, Akaso, iPhone, micrófono Insta360).

## Paso 2: Investigación (búsquedas en paralelo, en un solo turno)
1. **Pulso del día** con el Paso 2 del skill `redes` (viajes, el destino y la audiencia de `marca/perfil.md`).
2. **Destino**: miradores y lugares fotogénicos, mejor hora de luz (amanecer/atardecer, hora dorada de esas fechas),
   pronóstico del clima, estado de carreteras y cierres, precios de entrada y parqueo, eventos locales en esas
   fechas, datos curiosos poco conocidos.
3. **Qué funciona de ese destino**: videos recientes con muchas vistas sobre el lugar (TikTok, Reels, Shorts) y
   qué formato usan. Busca el hueco: lo que nadie está contando (ej. cuánto cuesta en COP, cómo llegar en moto).
Cita fuentes y fecha. Marca `[VERIFICAR]` lo que no esté confirmado (horarios, precios).

## Paso 3: Ideas de video (2 a 4) y recomendación de serie o videos aislados
Usa el formato "Idea de video" del skill `redes` y pásalas por su filtro de algoritmo. Mezcla: una apuesta segura
(formato que ya funcionó, según `aprendizajes.md`), una tendencia adaptada y un experimento. Para cada idea indica
el hook visual que hay que conseguir sí o sí.

Antes de la lista de tomas, **recomienda si conviene una serie o videos aislados**, con el porqué:
- Serie cuando el viaje da para 3 o más entregas con un hilo común (una ruta por etapas, una región, un reto, un
  presupuesto total) y la audiencia querrá ver "la siguiente parte". Propón nombre, número de partes, la intro fija y
  el flujo de cada episodio, y qué tomas repetir en cada parada para que la serie se reconozca.
- Aislados cuando los momentos no se conectan entre sí o cada uno funciona mejor solo (un dato viral, un lugar
  puntual, una tendencia del día).
- Mixto: serie principal más 1-2 videos aislados que aprovechen una tendencia.
El usuario decide; guarda la decisión en `proyecto.md` y, si es serie, crea `marca/series/<serie>.md`.

## Paso 4: Lista de tomas por idea

```
### Idea N: [título]
Toma imprescindible para el hook: [qué, dónde, cámara, cómo]

| # | Momento / lugar | Toma | Cámara y montaje | Modo / ajuste | Duración a grabar | Para qué sirve |
|---|---|---|---|---|---|---|
```

Repertorio a combinar según la idea:
- **Insta360 X4 Air en la moto**: palo invisible desde el costado o atrás (tercera persona, "dron" falso), montaje en
  el casco (POV con manos y manubrio), montaje bajo (rueda y asfalto), paso por curvas y túneles. Graba en 360 y deja
  el encuadre para el reencuadre en Insta360 Studio. Revisa en la app qué modos tiene la cámara (timelapse/hyperlapse,
  cámara lenta) antes de proponer uno.
- **Akaso**: POV de pecho, tomas rápidas de acción, segunda cámara para cubrir un mismo momento desde otro ángulo.
- **iPhone**: hablar a cámara (llegada, reacción, dato útil), detalles (comida, tickets, precios, letreros), cámara
  lenta, timelapse del atardecer, fotos para el carrusel de la serie.
- **Siempre**: toma de establecimiento del lugar, llegada, 3-5 detalles, una reacción real, 10 s de sonido ambiente
  sin hablar, y tomas para el cierre (alejarse, atardecer, moto yéndose).
- **Transiciones planeadas**: match cut (mismo movimiento o encuadre en dos lugares), pasar la mano por la lente,
  giro del 360 para cambiar de escena.
- **Notas de voz en el momento**: grabar en el iPhone 20-30 s de lo que siente y piensa en el lugar. Le dan a la voz en
  off detalles reales y, si el usuario lo autoriza, también sirven como muestras para `viajero-voz`.

## Paso 5: Checklist de salida
- Baterías, memoria libre (el 360 ocupa mucho: calcula los minutos según la resolución) y limpieza de lentes.
- Micrófono Insta360 dentro del casco y emparejado; prueba de audio antes de arrancar.
- Seguridad: configura y monta las cámaras antes de arrancar; nada de manipular cámaras o el celular en marcha.
  Respeta las normas locales sobre cámaras en el casco y drones.
- Para la edición: nombra o anota el orden de los clips (o graba las escenas en orden).

## Al terminar
- Guarda las ideas en `marca/ideas.md` (estado: planeada) y el radar en `marca/tendencias.md`.
- Crea la carpeta de proyecto `AAAA-MM-DD-destino\` (con `scripts/nuevo_proyecto.ps1`) con `brutos\` vacío y `proyecto.md` con las ideas y la lista de
  tomas. Así, cuando el usuario deje los videos, `viajero-guion` ya conoce el plan.
- Entrada en `marca/historial.md`.
