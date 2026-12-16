# How-to: cómo usar el kit

Esta guía asume que ya instalaste el kit ([INSTALAR.md](../INSTALAR.md)). Todo se hace hablándole a Claude en español
dentro de la carpeta de tu proyecto.

## 1. La idea central: una carpeta por proyecto

**Cada proyecto (un video, un carrusel, una campaña) vive en su propia carpeta y Claude se abre dentro de ella.** Ahí
queda todo: el material en bruto, los audios, la identidad de marca, los guiones, el trabajo intermedio y las entregas.
Así nada se mezcla, puedes retomar un proyecto meses después y Claude solo lee lo de esa carpeta (gasta menos y se
equivoca menos).

```
2026-12-04-cascada-3-planes\          <- un proyecto (fecha + nombre corto)
├── CLAUDE.md                         instrucciones de la carpeta para Claude (ya vienen listas)
├── proyecto.md                       ficha: idea, orden de clips, mapa del material, decisiones, estado
├── marca\                            EL KIT DE MARCA del proyecto (ver sección 3)
│   ├── perfil.md                     quién eres, audiencia, tono, pilares, objetivos
│   ├── identidad-visual.md           colores, tipografías, estilo, zonas seguras (lo lee Claude)
│   ├── identidad.json                lo mismo en formato para los scripts
│   ├── fuentes\                      archivos de tus tipografías (.ttf / .otf)
│   ├── luts\                         look de color (.cube)
│   ├── musica\                       música libre de derechos + licencias.md
│   ├── guiones\ series\              guiones aprobados y series
│   ├── estilo-perfil\                captions reales tuyos (para que los textos suenen a ti)
│   └── aprendizajes.md historial.md ideas.md metricas.md tendencias.md
├── brutos\                           videos originales: NUNCA se modifican
├── audios\                           voz en off, notas de voz
├── referencias\                      inspiración: capturas, enlaces, ejemplos
├── trabajo\                          intermedios (se pueden borrar al terminar)
└── salida\                           renders finales, portadas, carruseles
```

Crear un proyecto:
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.claude\skills\viajero\scripts\nuevo_proyecto.ps1" -Nombre cascada-3-planes
```
Por defecto lo crea en `Documentos\Contenido\AAAA-MM-DD-nombre`. Cambia el lugar con `-Destino D:\Videos`.
**Reutilizar tu marca** en otro proyecto (sin volver a configurarla): `-MarcaDe <carpeta del proyecto anterior>` copia su
`marca\`. Si prefieres una sola marca compartida, trabaja varios videos dentro de un mismo proyecto o enlaza la carpeta.

Luego abre Claude dentro de la carpeta (`cd <carpeta>` y `claude`; o abre la carpeta en VS Code y la extensión de Claude).
Con la plantilla, esa sesión arranca como **distribuidor** (ver sección 8).

> También puedes decirle a Claude: "Crea el proyecto Cascada y organiza los videos que tengo en Descargas dentro de
> `brutos`". Te preguntará antes de mover archivos.

### Dos modos: con marca o edición directa

Al empezar un proyecto, Claude pregunta si quieres **montar una identidad de marca** o **ir directo a la edición**. En
edición directa solo se usa el motor de video (montaje, color, audio, subtítulos, render) con fuente y colores base, sin
perfil, tendencias ni captions; puedes pasar al modo Marca más adelante.

## 2. Qué poner en cada carpeta

| Carpeta | Qué va | Consejos |
|---|---|---|
| `brutos\` | Videos tal como salen de la cámara (Insta360 ya reencuadrado/exportado plano, Akaso, iPhone) y fotos | Nómbralos `01_llegada.mp4`, `02_...` si importa el orden, o dilo en `proyecto.md`. Nunca los edites: Claude trabaja con copias en `trabajo\` |
| `audios\` | Tu voz en off (un archivo por bloque: Aud1, Aud2...), notas de voz con lo que sentiste | Grábala en un lugar sin eco, con el mismo micrófono. Las notas de voz le dan al guion detalles reales |
| `referencias\` | Videos o capturas que te gustan, portadas, estilos de edición | Ponles un nombre que diga qué te gusta de cada una |
| `marca\` | Tu kit de marca | Sección 3 |

## 3. El kit de marca (identidad)

Es lo que hace que todo lo que produzca Claude se vea y suene a ti. Se llena una vez y se va afinando.

**Perfil (`marca\perfil.md`).** No necesitas llenarlo a mano: di `/viajero revisa mi perfil` y Claude lo completa
viendo tu Instagram/TikTok (solo lectura, tú inicias sesión), o responde sus preguntas de onboarding: qué haces, para
quién, tono, 3 pilares de contenido, objetivo a 90 días, equipo, cuentas que admiras y qué no harías nunca.

**Colores.** Elige 4-6: principal (títulos, precios, subtítulos), secundario (etiquetas), acento, claro, oscuro (sombras
y degradados) y blanco. Dile a Claude: *"Arma mi identidad visual: principal #FFE373, secundario #5A2D12..."* y él
actualiza `identidad-visual.md` e `identidad.json`. Anota combinaciones que no se leen.

**Tipografías.** Una para títulos y precios, una para subtítulos y texto secundario. Copia los archivos `.ttf`/`.otf` a
`marca\fuentes\` y di cuáles son cuáles. Dos advertencias: (1) revisa la licencia, muchas fuentes decorativas son "solo
uso personal" y no permiten monetizar ni trabajar con marcas; opciones libres en Google Fonts o Fontsource; (2) comprueba
que tengan tildes, ñ, ¿ y $ (el kit avisa si falta algún carácter).

**Look de color (LUT).** Un ajuste sutil y constante de contraste, saturación y brillo: pídele a Claude
*"crea mi LUT con contraste 1.06, saturación 1.06 y brillo 0.98"*. Se aplica después de igualar las cámaras y mantiene
el mismo look en video y carruseles.

**Música.** Solo música libre de derechos o con licencia: guárdala en `marca\musica\` y registra cada pista en
`licencias.md`. Lo más simple: el kit entrega el video **sin música** y tú añades el audio de la biblioteca de la red al
publicar (así no hay problemas de derechos).

**Tu voz escrita.** Pega 10-20 captions que escribiste tú en `marca\estilo-perfil\captions-reales.md`: Claude los imita
y evita el tono de IA.

**Aprendizajes.** `marca\aprendizajes.md` empieza con reglas probadas por defecto. Cada vez que corrijas algo ("los
subtítulos más arriba", "no uses esa palabra") Claude lo anota ahí para no repetirlo.

## 4. Flujo de un video

Di `/viajero nuevo video` (o cuéntale: *"Te dejé los videos de la cascada en brutos, el orden es..."*). El flujo:

```
Memoria y proyecto → 1 Guion → [apruebas] → 2 Voz en off → 3 Edición → [apruebas el borrador]
→ 4 Render final por red → 5 Publicación (caption, hashtags, portada, horario) → 6 Registro
```

1. **Antes de grabar:** *"Voy para Banff el sábado en moto, ¿qué tomas hago?"* (skill `viajero-tomas`): investiga tendencias
   y el destino, propone ideas con el gancho visual que debes conseguir y una lista de tomas por cámara.
2. **Guion:** *"Hazme el guion"*. Claude hace inventario de tus brutos, mira una hoja de contacto, transcribe lo que
   hablas, te pregunta lo que falta (la experiencia, ¿serie o video aislado?, red y duración) y propone 3 hooks más una
   tabla de tomas, voz en off, textos y animaciones. Lo ajustas y apruebas.
3. **Voz:** grabas tú la narración con el guion (recomendado) y la dejas en `audios\`, o usas la voz clonada
   (opcional; si se publica, etiqueta como contenido de IA).
4. **Edición:** normaliza cámaras, iguala el color, limpia los clips donde hablas, monta con el ritmo de la voz, mezcla
   el audio, propone animaciones (mapas, títulos de lugar, precios) y subtítulos. Entrega un **borrador liviano**.
5. **Borrador:** lo ves, pides cambios (todos juntos en cada ronda) y solo cuando dices explícitamente *"apruebo el
   borrador"* hace el render final: 9:16 1080x1920 más versión sin música, portada y, si quieres, 4:5 o 16:9.
6. **Publicación y registro:** caption con tu voz, máximo 5 hashtags en Instagram, palabras clave habladas, horario; el
   kit **no publica por ti**. A las 48 h y 7 días le pasas las estadísticas (capturas) y las registra y analiza.

Cuando termina una etapa, Claude actualiza `proyecto.md` y te sugiere abrir una conversación nueva con
`/viajero continúa <proyecto>`: así cada sesión es corta y barata.

## 5. Qué pedirle a cada skill

| Quieres... | Di algo como... | Skill |
|---|---|---|
| Ideas y tomas para un viaje | "Voy para X, qué grabo" | `viajero-tomas` |
| Guion con hook | "Hazme el guion de este video" | `viajero-guion` |
| Editar, color, subtítulos, render | "Edita el video con el guion aprobado" | `viajero-edicion` |
| Auditar y mejorar tu perfil | "Revisa mi Instagram" | `viajero-perfil` |
| Captions que suenen a ti | "Escribe el caption de este video" | `viajero-perfil` / `redes` |
| Ideas del día, tendencias, algoritmo | "¿Qué subo hoy?", "¿por qué no pegó este video?" | `redes` |
| Calendario | "Plan de contenido para el mes" | `redes` |
| Repartir una tarea al modelo barato | "Reparte esta tarea" | `distribuidor` |
| Carrusel | "Arma el carrusel de precios con estas fotos" | `viajero-edicion` + `scripts/carrusel.py` |

## 6. Motor de montaje (para el que quiere repetir resultados)

Los montajes se describen en `trabajo\montaje.json` (segmentos, voces, subtítulos, tarjetas) y se generan con:
```powershell
& "$env:USERPROFILE\.kit-contenido\venv\Scripts\python.exe" -I "$env:USERPROFILE\.claude\skills\viajero\scripts\montar_reel.py" trabajo\montaje.json
```
`--final` para el render final, `--solo 2,3` para regenerar solo algunos segmentos. Claude escribe y mantiene ese JSON;
un ejemplo completo está en `scripts\ejemplo_montaje.json`. Los carruseles, con `carrusel.py` y un `carrusel.json`.

## 7. Buenas prácticas

- Un proyecto = una carpeta; abre Claude dentro de ella.
- Un guion aprobado antes de editar y un borrador aprobado antes del render final.
- No renombres ni edites `brutos\`.
- Después de cada corrección, pregunta "¿lo anotaste en aprendizajes?" las primeras veces: así el kit aprende tu estilo.
- Revisa cifras y datos del lugar (Claude marca `[VERIFICAR]` lo que no está confirmado). Los precios, siempre contra la
  web oficial.
- Si Claude insiste en preguntar lo que ya dijiste, revisa que `marca\perfil.md` esté lleno.

## 8. Ahorro de modelos: el distribuidor

La sesión de cada proyecto arranca como un agente **distribuidor** en Sonnet que reparte el trabajo: lo mecánico a Haiku,
lo técnico a Sonnet y lo creativo o estratégico a Opus. No tienes que hacer nada. Detalles y ajustes en
[DISTRIBUIDOR.md](DISTRIBUIDOR.md). Si en una etapa quieres conversar mucho sobre el guion o el calendario, Claude te
sugerirá `/model opus` y vuelves a `/model sonnet` después.

## 9. Preguntas frecuentes

**¿Funciona sin las animaciones de HyperFrames?** Sí. Subtítulos, tarjetas de datos, color, mezcla y carruseles son del
kit; HyperFrames añade mapas animados y títulos complejos.

**¿Necesito GPU?** No. El render y la transcripción corren en CPU (más lentos: ~2x la duración del audio con el modelo
`turbo`); por eso los borradores son pequeños.

**¿Puedo usar otro idioma?** Sí: cambia `--idioma` en `transcribir.py` (Claude lo hace) y define tu idioma en `marca\perfil.md`.

**¿Y si no soy de viajes?** Cambia el nicho en `marca\perfil.md` y los perfiles de cámara en
`viajero-edicion\resources\camaras.md`; el resto del flujo es el mismo.

**¿Dónde queda mi información?** Solo en tu carpeta de proyecto y en tu `~\.claude`. El kit no envía nada a ningún sitio;
las búsquedas de tendencias las hace Claude con sus herramientas web.
