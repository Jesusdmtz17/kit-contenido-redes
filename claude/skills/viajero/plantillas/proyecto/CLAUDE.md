# Proyecto de contenido

Esta carpeta es **un proyecto**: todo lo suyo vive aquí (material, marca, trabajo y entregas). Abre Claude dentro de
ella.

- `marca/` es la memoria de la marca: léela antes de trabajar y actualízala sobre la marcha (perfil, identidad visual,
  aprendizajes, historial). `marca/identidad-visual.md` manda en colores, fuentes y zonas seguras.
- `brutos/` videos originales (nunca se modifican) · `audios/` voz en off y notas de voz · `referencias/` inspiración ·
  `trabajo/` intermedios (se pueden borrar) · `salida/` renders finales · `proyecto.md` ficha y estado.
- El flujo completo vive en el skill `viajero` (`/viajero`); el reparto por costo, en el skill `distribuidor`.

## Reglas de este proyecto
- Reparto de modelos: delegar a `viajero-asistente` (Haiku), `viajero-tecnico` (Sonnet) y `viajero-estratega` (Opus) es
  parte del flujo y está autorizado; no hace falta preguntar antes. Usa siempre el modelo más barato que haga bien la tarea.
- Nunca renderices el video final hasta que la persona apruebe explícitamente un borrador liviano.
- Nada de música comercial dentro del render. Nada se publica sin que la persona lo haga.
- Una etapa por sesión: al cerrarla actualiza `proyecto.md` y sugiere abrir una conversación nueva con
  `/viajero continúa <proyecto>`.
