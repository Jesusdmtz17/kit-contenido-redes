# Análisis de métricas y diagnóstico

## Métricas que importan (y cómo calcularlas)

| Métrica | Fórmula | Qué dice |
|---|---|---|
| Retención a 3 s (hook rate) | Vistas que pasan de 3 s / vistas totales | Si el hook funciona |
| Tiempo medio de reproducción / duración | Avg watch time / duración del video | Si el desarrollo sostiene |
| Tasa de vistas completas | Vistas completas / vistas | Si el final y el ritmo funcionan |
| Tasa de compartidos | Compartidos / alcance (o vistas) x 100 | Potencial viral |
| Tasa de guardados | Guardados / alcance x 100 | Valor percibido |
| Tasa de comentarios | Comentarios / alcance x 100 | Conversación |
| Conversión a seguidores | Seguidores ganados / alcance x 1000 | Si el video da razón para seguir |
| % alcance a no seguidores | Alcance no seguidores / alcance total | Si el algoritmo lo está expandiendo |
| Fuentes de tráfico | For You / Explorar / Perfil / Búsqueda / Seguidores | Por dónde llega la audiencia |
| CTR de miniatura (YouTube) | Clics / impresiones | Si título y miniatura atraen |

Compara siempre **contra la mediana de los últimos 10-20 videos de la propia cuenta**, no contra cifras genéricas
de internet. Un video "bueno" es el que supera la mediana propia; uno "outlier" el que la supera 2-3 veces o más.

Referencias orientativas (varían mucho por nicho y tamaño; úsalas solo si no hay histórico):
- Retención a 3 s: por debajo de ~50-60% suele indicar un hook débil.
- Tiempo medio de reproducción: por encima de ~50-70% de la duración en videos cortos es sólido.
- Compartidos y guardados: lo que más diferencia a los videos que despegan; vigilar su tendencia más que su valor absoluto.

## Árbol de diagnóstico: ¿dónde se rompió el embudo?

```
¿Pocas impresiones / vistas iniciales muy bajas?
├── Sí -> Problema de distribución
│   ├── ¿Contenido reciclado, marca de agua, audio no permitido, posible infracción? -> corregir
│   ├── ¿Cuenta publicando muy irregular o borrando videos? -> estabilizar cadencia
│   └── ¿Nicho poco claro (el algoritmo no sabe a quién mostrarlo)? -> definir 3 pilares de contenido
└── No -> ¿La retención a 3 s es baja?
    ├── Sí -> Problema de HOOK: primer fotograma, texto, primera frase (ver hooks-y-guiones.md)
    └── No -> ¿El tiempo medio cae mucho a mitad del video?
        ├── Sí -> Problema de RITMO/DESARROLLO: mira la curva de retención, en qué segundo cae, y qué pasa en ese segundo
        └── No -> ¿Buena retención pero pocos compartidos/guardados?
            ├── Sí -> Problema de VALOR: entretiene pero no es útil ni identificable; añadir motivo para enviarlo o guardarlo
            └── No -> ¿Buen alcance pero pocos seguidores ganados?
                ├── Sí -> Problema de IDENTIDAD: falta serie/formato reconocible, el perfil no convence (bio, grilla, fijados)
                └── No -> El video funciona: replica el formato, haz parte 2 y variantes
```

## Lectura de la curva de retención

- **Caída fuerte en 0-3 s**: hook. Probar otro primer fotograma y texto.
- **Caída en escalón a mitad**: algo concreto en ese segundo (intro tardía, explicación larga, cambio de tema, audio flojo). Señalar el segundo y proponer el corte.
- **Caída suave y constante**: ritmo general lento; más cortes, menos palabras.
- **Sube al final o supera el 100%**: repeticiones; el loop funciona. Replicar.
- **Pico en un punto intermedio**: la gente rebobina; ese momento es oro, puede ser el hook de un video nuevo.

## Auditoría de perfil (checklist)

1. **Primera impresión (5 segundos de un visitante)**
   - Foto de perfil reconocible, nombre con palabra clave buscable ("Marca | Tema principal"), bio que dice qué gano si te sigo + CTA + link.
   - Videos fijados: los 3 mejores para convertir a seguidor (presentación, mejor viral, prueba social u oferta).
   - Grilla coherente: portadas con estilo y texto consistentes.
2. **Pilares de contenido**: 3-4 temas que repiten. Si hay más de 5 o ninguno claro, el algoritmo no sabe a quién mostrarlo.
3. **Consistencia**: frecuencia y días de publicación de las últimas 4-8 semanas.
4. **Top 5 vs bottom 5**: comparar formato, hook, duración, tema, audio y hora. Las diferencias son la estrategia.
5. **Comentarios**: qué pregunta o pide la gente; tono de la comunidad; si la marca responde.
6. **Competencia y referentes**: 3 cuentas; sus 5 videos más vistos recientes; qué formato repiten; qué hueco no cubren.

## Experimentos (un cambio a la vez)

Cada recomendación importante se convierte en experimento:

```
Hipótesis: si [cambio], entonces [métrica] mejora porque [razón].
Variable que cambia: [solo una: hook / duración / audio / formato / hora]
Videos de prueba: 3-5
Métrica de éxito: [ej. retención a 3 s > mediana + 10 puntos]
Resultado: [rellenar]
Decisión: adoptar / descartar / iterar
```

Registra el resultado en `marca/aprendizajes.md`.

## Plan de crecimiento de 90 días (estructura)

- **Semanas 1-2 · Fundaciones**: auditoría, perfil optimizado, 3 pilares, 2-3 formatos de serie, banco de 30 ideas, línea base de métricas.
- **Semanas 3-6 · Volumen y prueba**: alta frecuencia (idealmente diario en la plataforma principal), testear hooks y formatos, Trial Reels, colaboraciones.
- **Semanas 7-10 · Doblar lo que funciona**: 70% de formatos ganadores, partes 2, series, reutilización entre plataformas.
- **Semanas 11-13 · Comunidad y conversión**: lives, respuestas a comentarios en video, UGC, CTA de venta suave, evaluar resultados vs objetivo.

Revisión semanal: top y bottom 3 de la semana, qué aprendimos, qué cambia la semana siguiente.
