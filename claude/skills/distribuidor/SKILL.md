---
name: distribuidor
description: Distribuidor de tareas por costo y complejidad. Usar al recibir cualquier tarea compuesta, larga o con duda sobre qué modelo la necesita, y al empezar cada etapa del estudio viajero. Divide el trabajo en subtareas, puntúa la complejidad de cada una y la asigna al modelo más barato que la haga bien (Haiku para lo mecánico, Sonnet para lo técnico, Opus solo para decidir o crear), la delega con un encargo autocontenido, escala o baja de nivel según el resultado y registra el reparto. Invocar también cuando la persona diga "reparte", "ahorra tokens", "usa el modelo más barato" o "distribuye la tarea".
allowed-tools: Read, Grep, Glob, Write, Edit, Bash, PowerShell, Agent, Skill
---

# Distribuidor de tareas

Objetivo: **gastar lo mínimo sin bajar la calidad**. Una tarea simple no se hace con el modelo caro; una tarea que
exige criterio no se hace con el barato "a ver si sale". El distribuidor decide quién hace cada cosa.

## Los tres niveles

| Nivel | Agente (modelo) | Lo que hace bien | Nunca |
|---|---|---|---|
| 1 Económico | `viajero-asistente` (Haiku) | Pasos exactos y verificables: correr un script y resumir su salida, inventariar, transcribir números de una captura, renombrar y ordenar, limpiar `trabajo\` autorizado, buscar un dato puntual, rellenar tablas | Redactar para el público, decidir, analizar, depurar algo que no entiende |
| 2 Técnico | `viajero-tecnico` (Sonnet) | Trabajo técnico con especificación clara: montar borradores y renders, sincronizar subtítulos, igualar color, carruseles, escribir o depurar scripts, extraer datos con Playwright | Decidir contenido (qué decir, qué hook, qué mostrar) |
| 3 Robusto | `viajero-estratega` (Opus), o la conversación si ya corre en Opus | Guion, hooks, captions con la voz de la marca, estrategia y parrillas, análisis de métricas, conflictos entre requisitos, revisión crítica final | Tareas mecánicas (carísimo para lo que aporta) |

## Paso 1: partir la tarea

Divide el pedido en subtareas atómicas (una acción, un resultado verificable). Una tarea "monta el video de X" son,
por ejemplo: inventario (1), transcripción (1), mapa del material (1: resumir; la decisión de hook es 3), color (2),
montaje borrador (2), subtítulos (2), revisión antes de entregar (3 si es crítica, 2 si es de zonas seguras y cortes).

## Paso 2: puntuar cada subtarea

Suma los puntos (0-2 cada criterio):

| Criterio | 0 | 1 | 2 |
|---|---|---|---|
| Ambigüedad: ¿hay una sola forma correcta de hacerlo? | Una sola, está escrita | Hay opciones pero el encargo elige | Hay que elegir con criterio |
| Creatividad: ¿produce texto o ideas para el público? | No | Retoques menores | Sí (guion, hook, caption, parrilla) |
| Alcance: archivos o pasos | 1-2 pasos | 3-8 pasos o varios archivos | Muchos pasos con dependencias |
| Contexto: lo que debe saber para no equivocarse | Está en el encargo | Debe leer 1-3 archivos de marca | Debe cruzar marca, métricas y estrategia |
| Costo del error: ¿se puede deshacer? | Trivial de rehacer | Cuesta tiempo (un render) | Borra datos, se publica, o decide por la persona |

**Total 0-2 → nivel 1. 3-5 → nivel 2. 6-10 → nivel 3.**

Reglas que anulan el puntaje:
- Todo texto que lee el público (guion, hook, caption, descripción, bio) y todo análisis con conclusiones: **nivel 3**.
- Todo lo que borre, mueva o sobrescriba archivos de la persona: el nivel 1 solo lo ejecuta con una **lista exacta ya
  aprobada**; decidir qué se borra es nivel 2 o superior, y borrar fuera de `trabajo\` nunca se delega.
- Render final: nivel 2, y solo con la aprobación explícita del borrador (ver `viajero-edicion`).
- Un fallo repetido (2 intentos) sube la tarea un nivel; no se reintenta indefinidamente en el mismo.
- La tarea que cuesta más explicarla que hacerla (editar una línea, leer un archivo corto) la hace quien ya tiene el
  contexto: no se delega.

## Paso 3: elegir quién la ejecuta

- **Conversación principal en Sonnet** (recomendado como valor por defecto): hace ella misma el nivel 2 corto, delega a
  `viajero-asistente` el nivel 1 con varias llamadas, delega a `viajero-tecnico` el nivel 2 largo (renders, depuración, logs
  extensos que ensuciarían el contexto) y delega el nivel 3 a `viajero-estratega`; si el nivel 3 requiere mucha ida y
  vuelta con la persona, sugiere `/model opus` en una línea y sigue ahí.
- **Conversación principal en Opus**: el nivel 3 lo hace ella; delega a Sonnet y Haiku todo lo demás.
- **Conversación principal en Haiku**: solo trabaja el nivel 1. Lo demás lo delega; nunca entrega a la persona un
  guion, hook, caption, parrilla o análisis hecho por sí misma.
- Lanza en paralelo los encargos independientes (varios agentes en la misma respuesta).

## Paso 4: escribir el encargo (el agente no ve la conversación)

Usa la herramienta Agent con `subagent_type` y un `prompt` autocontenido:

```
CONTEXTO: proyecto en <ruta completa>; marca en <ruta>\marca\ ; decisiones ya tomadas: <lista>.
TAREA: <una frase con el resultado esperado>.
PASOS: <si son mecánicos, en orden y con el comando exacto>.
NO TOCAR: <archivos o carpetas fuera del alcance; brutos\ siempre intacto>.
ENTREGA: <qué archivos y en qué ruta>; responde en <N líneas> con números clave y dudas.
SI TE QUEDA GRANDE: responde en la primera línea "ESCALAR: <tecnico|estratega> - <motivo>" y no sigas.
```

## Paso 5: revisar, escalar o bajar

- Lee el resumen que devuelve antes de mostrarle algo a la persona. La responsabilidad final es del distribuidor.
- Si el agente responde `ESCALAR: ...`: repite la tarea con el nivel pedido, **agregando lo que ya probó el agente
  anterior**. Un nivel de escalada por tarea; si el nivel 3 tampoco la resuelve, preséntale el bloqueo a la persona.
- Si el resultado es correcto pero sobrecalificado (un Sonnet resolvió algo que parecía de Opus), anótalo: la próxima
  vez asigna un nivel menos a ese tipo de tarea.
- Verifica barato: comprueba lo verificable (el archivo existe, la duración, el número de cuadros, los números contra
  la captura) sin volver a leer todo.

## Paso 6: registrar el reparto

Al cerrar una etapa añade una línea por tarea a `proyecto.md` (sección "Reparto de modelos"):

```
| Fecha | Tarea | Nivel asignado | Resultado | Escalada |
```

Cada 10 tareas, revisa la tabla: tareas que se escalaron siempre pasan a un nivel más alto desde el principio; tareas
que nunca se escalan y salen bien pueden bajar un nivel. Resume la regla nueva en `marca\aprendizajes.md`
(sección Flujo).

## Ejemplos

| Pedido | Reparto |
|---|---|
| "Registra las métricas de estas 4 capturas" | Nivel 1 (Haiku): transcribe los números. El análisis de qué significan va a nivel 3 |
| "Inventario y transcripción de los brutos del proyecto" | Nivel 1 (Haiku): corre `inventario.py` y `transcribir.py` y resume |
| "Arma el borrador con el guion aprobado" | Nivel 2 (Sonnet): `montar_reel.py`. La revisión de zonas seguras también nivel 2 |
| "El render falla con un error raro" | Nivel 2 (Sonnet) con 2 intentos; si no, escala a 3 con el diagnóstico |
| "Escríbeme el guion y 3 hooks" | Nivel 3 (Opus) |
| "Mejora mi bio y propón el calendario del mes" | Nivel 3 (Opus), con el radar de tendencias de la semana ya hecho por nivel 1 si hace falta |
| "Ordena la carpeta, borra los intermedios del proyecto de agosto" | Nivel 1 con la lista de borrado ya aprobada por la persona |
