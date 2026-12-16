# Verifica que el kit tenga todo lo necesario. Uso: powershell -NoProfile -ExecutionPolicy Bypass -File verificar_entorno.ps1
# KIT_HOME (variable de entorno) cambia la carpeta de herramientas; por defecto %USERPROFILE%\.kit-contenido
$ok = $true
function Revisar($nombre, $condicion, $ayuda) {
    if ($condicion) { Write-Output "[OK]    $nombre" }
    else { Write-Output "[FALTA] $nombre -> $ayuda"; $script:ok = $false }
}

$kit = if ($env:KIT_HOME) { $env:KIT_HOME } else { Join-Path $env:USERPROFILE ".kit-contenido" }
$ffmpeg = Get-Command ffmpeg -ErrorAction SilentlyContinue
if (-not $ffmpeg) { $ffmpeg = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -First 1 }
$nodeVer = (node --version 2>$null) -replace 'v', ''
$skills = Join-Path $env:USERPROFILE ".claude\skills"
$agentes = Join-Path $env:USERPROFILE ".claude\agents"

Revisar "Skills del kit (viajero, redes, distribuidor)" ((Test-Path "$skills\viajero\SKILL.md") -and (Test-Path "$skills\redes\SKILL.md") -and (Test-Path "$skills\distribuidor\SKILL.md")) "Ejecutar instalar.ps1 del repositorio"
Revisar "Agentes del kit (asistente, tecnico, estratega)" ((Test-Path "$agentes\viajero-asistente.md") -and (Test-Path "$agentes\viajero-tecnico.md") -and (Test-Path "$agentes\viajero-estratega.md")) "Ejecutar instalar.ps1 del repositorio"
Revisar "FFmpeg (con filtro whisper)" ($null -ne $ffmpeg) "winget install Gyan.FFmpeg"
Revisar "Python del kit" (Test-Path "$kit\venv\Scripts\python.exe") "py -3.12 -m venv $kit\venv; $kit\venv\Scripts\python.exe -m pip install -r requirements.txt"
Revisar "Modelo Whisper small" (Test-Path "$kit\modelos\ggml-small.bin") "Descargar ggml-small.bin de huggingface.co/ggerganov/whisper.cpp a $kit\modelos"
Revisar "Modelo Whisper turbo" (Test-Path "$kit\modelos\ggml-turbo.bin") "Descargar ggml-large-v3-turbo-q5_0.bin como ggml-turbo.bin en $kit\modelos"
Revisar "Node.js 22+" ($nodeVer -and [int]($nodeVer.Split('.')[0]) -ge 22) "winget install OpenJS.NodeJS.LTS"
$mcpUsuario = (Get-Content -Raw "$env:USERPROFILE\.claude.json" -ErrorAction SilentlyContinue) -match '"playwright"'
Revisar "Playwright MCP (usuario)" $mcpUsuario "claude mcp add playwright -s user -- npx -y @playwright/mcp@latest --browser chrome --user-data-dir $kit\navegador"
Revisar "HyperFrames (animaciones, de terceros)" (Test-Path "$skills\hyperframes\SKILL.md") "npx skills add heygen-com/hyperframes -g -y -a claude-code -s hyperframes -s hyperframes-cli -s hyperframes-registry -s media-use --copy"
Write-Output "(Opcional) Voz clonada: $(if (Test-Path "$kit\venv-voz") { 'venv-voz presente' } else { 'no instalada; ver skill viajero-voz' })"

if ($ok) { Write-Output "`nTodo listo." } else { Write-Output "`nHay elementos pendientes." }
