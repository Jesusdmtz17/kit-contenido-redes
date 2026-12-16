# El distribuidor de tareas

Objetivo: **no pagar el modelo más caro por trabajo que uno barato hace igual de bien**, y no arriesgar la calidad
dándole al barato un trabajo que exige criterio.

## Los tres niveles

| Nivel | Modelo | Agente | Ejemplos |
|---|---|---|---|
| 1 Económico | Haiku | `viajero-asistente` | Inventariar brutos, correr scripts y resumirlos, transcribir números de capturas de estadísticas, ordenar o limpiar `trabajo\`, buscar un precio, actualizar tablas |
| 2 Técnico | Sonnet | `viajero-tecnico` | Montar borradores y renders, sincronizar subtítulos, igualar color, carruseles, depurar un script o un render, extraer datos con Playwright |
| 3 Robusto | Opus | `viajero-estratega` | Guion y hooks, captions con tu voz, estrategia y calendario, análisis de métricas, revisión crítica antes de entregar |

## Cómo decide

El skill `distribuidor` parte la tarea en subtareas, puntúa cada una (ambigüedad, creatividad, alcance, contexto, costo
del error; 0 a 2 puntos cada una) y asigna: 0-2 puntos = nivel 1, 3-5 = nivel 2, 6-10 = nivel 3. Hay reglas que anulan
el puntaje: todo texto para el público y todo análisis con conclusiones va a nivel 3; borrar archivos solo se delega con
una lista ya aprobada; el render final exige borrador aprobado; dos fallos seguidos suben la tarea un nivel.

## Cómo se activa

1. **Como agente principal del proyecto** (recomendado): las carpetas creadas con `nuevo_proyecto.ps1` traen
   `.claude/settings.json` con `"agent": "distribuidor"`. Al abrir Claude ahí, la sesión corre en Sonnet, reparte el
   trabajo y delega con encargos autocontenidos. También: `claude --agent distribuidor`.
2. **Como skill** en cualquier sesión: di "reparte esta tarea" o `/distribuidor`.
3. Dentro del skill `viajero`, el reparto se aplica solo en cada etapa.

## Escalar y bajar

- Un agente al que la tarea le queda grande responde `ESCALAR: <nivel> - <motivo>` en su primera línea, y el distribuidor
  repite la tarea en el nivel pedido sumando lo que ya se probó. Máximo una escalada por tarea.
- Haiku nunca entrega a la persona un guion, hook, caption o análisis hecho por sí mismo.
- Si una tarea sube de nivel siempre, desde la próxima vez se asigna más arriba; si nunca sube y sale bien, se puede
  bajar. El distribuidor lleva la cuenta en la tabla "Reparto de modelos" de `proyecto.md`.

## Ajustar a tu gusto

- Cambia el modelo por defecto de un agente editando `model:` en `~\.claude\agents\viajero-*.md` (valores: `haiku`,
  `sonnet`, `opus`; los alias se actualizan solos cuando salen versiones nuevas).
- Ajusta los umbrales o las reglas en `~\.claude\skills\distribuidor\SKILL.md` (y en `claude\skills\distribuidor` del repo).
- El modelo de tu conversación principal lo eliges con `/model`. Recomendado: Sonnet por defecto, Opus cuando haya
  guion o calendario con mucha ida y vuelta.
- Si no quieres el agente principal, borra `.claude\settings.json` del proyecto.

## Costos: orden de magnitud

Como regla práctica, cada nivel hacia arriba cuesta varias veces más por token. Un flujo típico de un video mueve la
mayor parte de los tokens en tareas de nivel 1 y 2 (inventario, transcripción, montaje, revisiones); con el reparto,
Opus solo interviene en guion, estrategia y captions.
