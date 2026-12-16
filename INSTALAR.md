# Instalación del kit

Funciona en **Windows 10/11** (los scripts usan PowerShell y winget). Necesitas Claude Code y una cuenta con acceso a
los modelos Haiku, Sonnet y Opus. Tiempo total: 15-30 minutos, casi todo descargas.

> **Para Claude:** si la persona te pidió instalar el kit, sigue esta guía en orden. Antes de cada descarga grande di
> cuánto pesa y espera un "sí". No instales HyperFrames ni la voz clonada sin confirmación (son de terceros y pesan).
> Si un paso falla, diagnostica la causa en vez de repetirlo. Al final ejecuta la verificación y la prueba rápida e
> informa qué quedó funcionando y qué no.

## Qué se instala y cuánto pesa

| Qué | Dónde | Tamaño aprox. | Obligatorio |
|---|---|---|---|
| Skills y agentes del kit | `%USERPROFILE%\.claude\skills` y `\agents` | < 5 MB | Sí |
| FFmpeg (versión "full", con filtro whisper) | winget `Gyan.FFmpeg` | ~200 MB | Sí |
| Python 3.12 | winget `Python.Python.3.12` | ~30 MB | Sí |
| Node.js LTS (22 o superior) | winget `OpenJS.NodeJS.LTS` | ~30 MB | Sí (Playwright y HyperFrames) |
| Visual C++ Redistributable | winget `Microsoft.VCRedist.2015+.x64` | ~15 MB | Sí |
| Entorno Python del kit (numpy, pillow, yt-dlp) | `%USERPROFILE%\.kit-contenido\venv` | ~150 MB | Sí |
| Modelos de Whisper (transcripción local) | `%USERPROFILE%\.kit-contenido\modelos` | ~500 MB (small) + ~550 MB (turbo) | Sí, para transcribir |
| Google Chrome | (lo instala la persona) | ~100 MB | Para `viajero-perfil` (Playwright) |
| HyperFrames (HeyGen, terceros) | `~\.claude\skills\hyperframes*` | ~50 MB | Opcional: animaciones |
| Voz clonada (Chatterbox) | `%USERPROFILE%\.kit-contenido\venv-voz` | 2-3 GB | Opcional, ver `viajero-voz` |

## Paso a paso

1. **Revisa Claude Code**: `claude --version`. Si el comando no existe en el PATH, el instalador busca el ejecutable
   de la extensión de VS Code; si no lo encuentra, te imprime el comando de Playwright para que lo ejecutes tú.
2. **Ejecuta el instalador** desde esta carpeta (la política de ejecución de Windows suele bloquear los `.ps1`, por eso
   se usa `-ExecutionPolicy Bypass`, que solo vale para ese comando):
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1
   ```
   Banderas útiles: `-SinModelos` (no descarga Whisper), `-SinProgramas` (ya tienes FFmpeg/Python/Node),
   `-SinPlaywright`, `-InstalarHyperFrames`, `-SoloArchivos` (solo copia skills y agentes), `-SoloVerificar`,
   `-DestinoHowto <carpeta>` / `-SinHowto` / `-SoloHowto` (PDF del how-to), `-KitHome D:\kit` (otra carpeta para las herramientas; se guarda como variable de usuario `KIT_HOME`).
3. **Si winget instaló algo nuevo**, abre una terminal nueva y vuelve a ejecutar el instalador (el PATH de la sesión
   no se refresca). Es idempotente: lo ya instalado se omite y lo distinto se respalda en `~\.claude\kit-respaldo-*`.
4. **Reinicia Claude Code** (o abre una sesión nueva) para que cargue los skills, los agentes y el MCP de Playwright.
5. **Verifica**:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1 -SoloVerificar
   & "$env:USERPROFILE\.kit-contenido\venv\Scripts\python.exe" -I .\herramientas\prueba_rapida.py
   ```
   La verificación debe mostrar todo en `[OK]` y la prueba rápida debe terminar en `PRUEBA OK`.
6. **Animaciones (opcional)**: `.\instalar.ps1 -InstalarHyperFrames` (necesita Node 22+).
7. **How-to en PDF (último paso, no te lo saltes):** el instalador genera una guía de uso en español como PDF para que
   la persona la lea con calma y la vuelva a consultar sin necesitar GitHub. **Pregúntale dónde quiere guardarla**
   (Escritorio, Documentos u otra carpeta) y ejecuta:
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1 -SoloHowto -DestinoHowto "<carpeta elegida>"
   ```
   (Si ejecuta el instalador completo en una terminal, el propio script le pregunta.) Al terminar, dile la ruta exacta
   del archivo `Kit de contenido - How-to.pdf` y sugiérele que lo deje a la mano. Usa Edge o Chrome, que ya vienen en
   Windows; se puede regenerar cuando quiera con el mismo comando.
8. **Tipografías de tu marca**: las colocas por proyecto en `marca\fuentes\` (ver el how-to). No hace falta instalarlas en Windows.

## Si algo falla

| Síntoma | Causa probable | Solución |
|---|---|---|
| "la ejecución de scripts está deshabilitada" | Política de ejecución | Usa `powershell -NoProfile -ExecutionPolicy Bypass -File ...` |
| "Application Control policy has blocked this file" | **Smart App Control** de Windows 11 bloquea DLL sin reputación | Usa herramientas que pasen por FFmpeg o binarios firmados (por eso la transcripción usa el filtro `whisper` de FFmpeg y no `faster-whisper`). No desactives Smart App Control sin saber que después no se puede volver a activar sin reinstalar Windows |
| "DLL load failed" / "module could not be found" | Falta el Visual C++ Redistributable | `winget install Microsoft.VCRedist.2015+.x64` |
| `ffmpeg` no se reconoce justo después de instalarlo | PATH de la sesión sin refrescar | Terminal nueva; los scripts del kit también lo buscan solos en las carpetas de winget |
| Los acentos salen como `Ã³` | Codificación de la consola | `[Console]::OutputEncoding = [Text.Encoding]::UTF8` antes de ejecutar |
| "Falta el modelo ... ggml-small.bin" | No se descargaron los modelos | Ejecuta el instalador sin `-SinModelos`, o descarga de huggingface.co/ggerganov/whisper.cpp (`ggml-small.bin` y `ggml-large-v3-turbo-q5_0.bin` guardado como `ggml-turbo.bin`) en `%USERPROFILE%\.kit-contenido\modelos` |
| Las herramientas `mcp__playwright__*` no aparecen | MCP no registrado o sesión vieja | `/mcp` en Claude Code y reconectar "playwright", o abrir una sesión nueva |
| El filtro `whisper` no existe en FFmpeg | FFmpeg sin whisper | Usar la compilación "full" de Gyan: `winget install Gyan.FFmpeg` |

## Actualizar o desinstalar

- Actualizar: `git pull` en este repositorio y volver a ejecutar `instalar.ps1`.
- Desinstalar: borra las carpetas `distribuidor`, `redes`, `viajero*` de `~\.claude\skills`, los cuatro agentes de
  `~\.claude\agents`, la carpeta `%USERPROFILE%\.kit-contenido` y, si quieres, `claude mcp remove playwright -s user`.
  Tus proyectos no se tocan.
