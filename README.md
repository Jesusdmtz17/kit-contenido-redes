# Kit de contenido para redes sociales y edición de video

Un estudio de producción dentro de Claude Code: planifica tomas, escribe guiones con ganchos, edita video (varias
cámaras, color, subtítulos, voz en off, animaciones), arma carruseles, revisa tu perfil y registra métricas. Nació para
contenido de viajes narrados (moto, cámara 360, iPhone) pero sirve para cualquier video vertical con voz en off.

Incluye un **distribuidor de tareas** que reparte el trabajo entre los modelos de Claude según su complejidad: lo
mecánico lo hace el modelo más económico (Haiku), lo técnico el intermedio (Sonnet) y solo lo creativo o estratégico el
más potente (Opus). Así no gastas el modelo caro en renombrar archivos.

## Qué trae

| Pieza | Para qué |
|---|---|
| `claude/skills/viajero` | Orquesta el flujo completo de un video: proyecto → guion → voz → edición → render → publicación → registro |
| `viajero-tomas` | "Voy para X": ideas de video y lista de tomas por cámara |
| `viajero-guion` | Analiza tus brutos y escribe el guion con hook, voz en off y marcas de animación |
| `viajero-edicion` | Normaliza cámaras, iguala color, limpia clips a cámara, mezcla audio, subtítulos, borrador y render |
| `viajero-voz` | (opcional) voz clonada local |
| `viajero-perfil` | Revisa tu Instagram/TikTok (solo lectura), audita el perfil y escribe captions que suenan a ti |
| `redes` | Estratega de algoritmos y tendencias: ideas, hooks, métricas, calendario |
| `distribuidor` | Reparte cada tarea al modelo más barato que la haga bien |
| `claude/agents` | `viajero-asistente` (Haiku), `viajero-tecnico` (Sonnet), `viajero-estratega` (Opus), `distribuidor` |
| `claude/skills/viajero/scripts` | Inventario, transcripción local, hojas de contacto, color, silencios, LUT, `montar_reel.py`, `carrusel.py`, `nuevo_proyecto.ps1` |
| `claude/skills/viajero/plantillas/proyecto` | Carpeta de proyecto lista para usar (marca, brutos, audios, referencias...) |

## Instalación rápida (Windows 10/11)

**Opción A, con tu Claude (recomendada):** abre Claude Code en esta carpeta y escribe:

> Instala este kit siguiendo INSTALAR.md

Claude revisa qué te falta, te dice cuánto pesa cada descarga, instala lo necesario y verifica que todo funcione.

**Opción B, a mano:**
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1
```
Añade `-InstalarHyperFrames` si quieres animaciones (mapas, títulos; es software de terceros).

## Primer uso

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\viajero\scripts\nuevo_proyecto.ps1" -Nombre mi-primer-video
cd <la carpeta que te indique>
claude
```
y dile: `/viajero nuevo video`. La guía completa, en español, está en **[docs/HOWTO.md](docs/HOWTO.md)**. Al terminar la instalación se genera como **PDF**
(`Kit de contenido - How-to.pdf`) en la carpeta que elijas (Escritorio, Documentos u otra), para leerla sin GitHub.

## Documentos

- [INSTALAR.md](INSTALAR.md): instalación paso a paso (para ti y para tu Claude).
- [docs/HOWTO.md](docs/HOWTO.md): cómo usar el kit, una carpeta por proyecto, flujo de un video.
- [docs/DISTRIBUIDOR.md](docs/DISTRIBUIDOR.md): cómo funciona el reparto entre modelos y cómo ajustarlo.
- [docs/APRENDIZAJES.md](docs/APRENDIZAJES.md): lecciones técnicas y de flujo aprendidas construyendo el kit.

## Privacidad y licencias

- El kit no incluye datos personales, cuentas, voces, fotos ni videos de nadie: toda la memoria de marca nace de
  plantillas vacías que se llenan en tu equipo.
- `viajero-perfil` solo lee tu perfil con tu sesión iniciada (tú inicias sesión; nunca se piden contraseñas).
- HyperFrames (HeyGen) y las fuentes que uses tienen sus propias licencias; revisa que permitan tu uso (muchas fuentes
  decorativas son "solo uso personal").
- Música: solo libre de derechos o con licencia propia.
