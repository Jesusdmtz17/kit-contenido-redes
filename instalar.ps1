<#
.SYNOPSIS
  Instala el kit de contenido para redes sociales y edicion de video (skills, agentes y herramientas).

.DESCRIPTION
  Es idempotente: lo que ya esta instalado se omite. Hace, en orden:
    1. Revisa/instala con winget: FFmpeg, Python 3.12, Node.js LTS, Visual C++ Redistributable.
    2. Crea las herramientas del kit en KitHome (por defecto %USERPROFILE%\.kit-contenido):
       entorno Python (venv) con las librerias y los modelos de Whisper para transcribir.
    3. Copia los skills y agentes a ~\.claude (respaldando lo que ya existia y sea distinto).
    4. Registra el MCP de Playwright a nivel de usuario (si encuentra el CLI de claude).
    5. (Opcional) Instala HyperFrames, software de terceros, para animaciones.
    6. Ejecuta la verificacion del entorno.

.PARAMETER KitHome            Carpeta de herramientas. Por defecto %USERPROFILE%\.kit-contenido
.PARAMETER ClaudeDir          Carpeta de configuracion de Claude. Por defecto %USERPROFILE%\.claude
.PARAMETER SoloArchivos       Solo copia skills y agentes (no instala programas, ni venv, ni modelos).
.PARAMETER SinModelos         No descarga los modelos de Whisper (~1 GB).
.PARAMETER SinProgramas       No usa winget (si ya tienes FFmpeg, Python y Node).
.PARAMETER SinPlaywright      No registra el MCP de Playwright.
.PARAMETER InstalarHyperFrames  Instala los skills de HyperFrames (HeyGen, terceros) con npx.
.PARAMETER SoloVerificar      Solo ejecuta la verificacion.
.PARAMETER DestinoHowto       Carpeta donde guardar el how-to en PDF (si no se indica, el script pregunta).
.PARAMETER SinHowto           No genera el PDF del how-to.
.PARAMETER SoloHowto          Solo (re)genera el PDF del how-to y termina.

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1
  powershell -NoProfile -ExecutionPolicy Bypass -File .\instalar.ps1 -InstalarHyperFrames
#>
param(
    [string]$KitHome = $(if ($env:KIT_HOME) { $env:KIT_HOME } else { Join-Path $env:USERPROFILE ".kit-contenido" }),
    [string]$ClaudeDir = (Join-Path $env:USERPROFILE ".claude"),
    [switch]$SoloArchivos,
    [switch]$SinModelos,
    [switch]$SinProgramas,
    [switch]$SinPlaywright,
    [switch]$InstalarHyperFrames,
    [switch]$SoloVerificar,
    [string]$DestinoHowto,
    [switch]$SinHowto,
    [switch]$SoloHowto
)
$ErrorActionPreference = "Stop"
$repo = $PSScriptRoot
$verificar = Join-Path $repo "claude\skills\viajero\scripts\verificar_entorno.ps1"

function Paso($t) { Write-Host "`n== $t" -ForegroundColor Cyan }
function Ok($t) { Write-Host "   [OK] $t" -ForegroundColor Green }
function Aviso($t) { Write-Host "   [!] $t" -ForegroundColor Yellow }

function Buscar-Ffmpeg {
    $c = Get-Command ffmpeg -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    $p = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\WinGet\Packages" -Recurse -Filter ffmpeg.exe -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($p) { return $p.FullName }
    return $null
}

function Instalar-Winget($id, $nombre, $presente) {
    if ($presente) { Ok "$nombre ya esta instalado"; return }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) { Aviso "No hay winget: instala $nombre a mano ($id)"; return }
    Write-Host "   Instalando $nombre ($id)..."
    winget install --id $id -e --accept-package-agreements --accept-source-agreements --silent
    if ($LASTEXITCODE -ne 0) { Aviso "winget devolvio $LASTEXITCODE para $nombre; revisalo" } else { Ok "$nombre instalado" }
}

function Generar-Howto {
    if ($SinHowto) { return }
    $carpeta = $DestinoHowto
    if (-not $carpeta) {
        $escritorio = [Environment]::GetFolderPath("Desktop")
        $documentos = [Environment]::GetFolderPath("MyDocuments")
        Write-Host "`nEl how-to (guia de uso en espanol) se guarda como PDF para que lo leas con calma y lo vuelvas a consultar."
        Write-Host "Donde quieres guardarlo?"
        Write-Host "  1) Escritorio  ($escritorio)"
        Write-Host "  2) Documentos  ($documentos)"
        Write-Host "  3) Otra carpeta"
        Write-Host "  4) No generarlo ahora"
        try { $op = Read-Host "Elige 1-4" } catch { $op = $null }
        switch ($op) {
            "1" { $carpeta = $escritorio }
            "2" { $carpeta = $documentos }
            "3" { $carpeta = Read-Host "Ruta de la carpeta" }
            default {
                Aviso "How-to omitido. Para generarlo despues: instalar.ps1 -SoloHowto -DestinoHowto <carpeta>"
                return
            }
        }
    }
    New-Item -ItemType Directory -Force -Path $carpeta | Out-Null
    $pdf = Join-Path $carpeta "Kit de contenido - How-to.pdf"
    $py = Join-Path $KitHome "venv\Scripts\python.exe"
    if (-not (Test-Path $py)) { $py = (Get-Command python -ErrorAction SilentlyContinue).Source }
    if (-not $py) { Aviso "No encuentro Python para generar el PDF; el how-to esta en docs\HOWTO.md"; return }
    & $py -I (Join-Path $repo "herramientas\generar_howto_pdf.py") --salida $pdf
    if ($LASTEXITCODE -eq 0) { Ok "How-to guardado en $pdf" } else { Aviso "No se pudo generar el PDF; el how-to esta en docs\HOWTO.md" }
}

if ($SoloHowto) { Generar-Howto; exit }

if ($SoloVerificar) { & powershell -NoProfile -ExecutionPolicy Bypass -File $verificar; exit }

# ---------- 1. Programas ----------
if (-not $SoloArchivos -and -not $SinProgramas) {
    Paso "1/6 Programas (winget)"
    Instalar-Winget "Gyan.FFmpeg" "FFmpeg" ($null -ne (Buscar-Ffmpeg))
    $py = Get-Command py -ErrorAction SilentlyContinue
    $tiene312 = $false
    if ($py) { & py -3.12 --version 2>$null | Out-Null; $tiene312 = ($LASTEXITCODE -eq 0) }
    Instalar-Winget "Python.Python.3.12" "Python 3.12" $tiene312
    $nodeOk = $false
    $nv = (node --version 2>$null) -replace 'v', ''
    if ($nv) { $nodeOk = ([int]$nv.Split('.')[0] -ge 22) }
    Instalar-Winget "OpenJS.NodeJS.LTS" "Node.js LTS" $nodeOk
    Instalar-Winget "Microsoft.VCRedist.2015+.x64" "Visual C++ Redistributable" $false
    Aviso "Si winget acaba de instalar algo, abre una terminal nueva para que el PATH se actualice y vuelve a ejecutar este script."
}

# ---------- 2. Herramientas del kit ----------
if (-not $SoloArchivos) {
    Paso "2/6 Herramientas del kit en $KitHome"
    New-Item -ItemType Directory -Force -Path $KitHome, (Join-Path $KitHome "modelos") | Out-Null
    $venvPy = Join-Path $KitHome "venv\Scripts\python.exe"
    if (-not (Test-Path $venvPy)) {
        Write-Host "   Creando entorno Python..."
        & py -3.12 -m venv (Join-Path $KitHome "venv")
        if ($LASTEXITCODE -ne 0) { throw "No pude crear el venv (necesitas Python 3.12; abre una terminal nueva si acabas de instalarlo)" }
    }
    & $venvPy -m pip install --quiet --upgrade pip
    & $venvPy -m pip install --quiet -r (Join-Path $repo "herramientas\requirements.txt")
    if ($LASTEXITCODE -ne 0) { throw "Fallo pip install" }
    Ok "Entorno Python listo"

    if (-not $SinModelos) {
        $modelos = @(
            @{ nombre = "ggml-small.bin"; url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.bin" },
            @{ nombre = "ggml-turbo.bin"; url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q5_0.bin" }
        )
        foreach ($m in $modelos) {
            $destino = Join-Path $KitHome "modelos\$($m.nombre)"
            if (Test-Path $destino) { Ok "$($m.nombre) ya existe"; continue }
            Write-Host "   Descargando $($m.nombre) (varios cientos de MB)..."
            $tmp = "$destino.part"
            $ProgressPreference = "SilentlyContinue"
            Invoke-WebRequest -Uri $m.url -OutFile $tmp
            Move-Item $tmp $destino
            Ok "$($m.nombre) descargado"
        }
    } else { Aviso "Modelos de Whisper omitidos (-SinModelos): la transcripcion no funcionara hasta descargarlos" }

    if ($KitHome -ne (Join-Path $env:USERPROFILE ".kit-contenido")) {
        [Environment]::SetEnvironmentVariable("KIT_HOME", $KitHome, "User")
        $env:KIT_HOME = $KitHome
        Ok "Variable de usuario KIT_HOME = $KitHome"
    }
}

# ---------- 3. Skills y agentes ----------
Paso "3/6 Skills y agentes en $ClaudeDir"
$sello = Get-Date -Format "yyyyMMdd-HHmmss"
$respaldo = Join-Path $ClaudeDir "kit-respaldo-$sello"

function Copiar-Carpeta($origen, $destino, $nombre) {
    if (Test-Path $destino) {
        $a = (Get-ChildItem $origen -Recurse -File | Where-Object { $_.FullName -notmatch "__pycache__" } | ForEach-Object { (Get-FileHash $_.FullName).Hash }) -join ""
        $b = (Get-ChildItem $destino -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch '__pycache__' } | ForEach-Object { (Get-FileHash $_.FullName).Hash }) -join ""
        if ($a -eq $b) { Ok "$nombre sin cambios"; return }
        New-Item -ItemType Directory -Force -Path $respaldo | Out-Null
        Copy-Item $destino (Join-Path $respaldo $nombre) -Recurse -Force
        Remove-Item $destino -Recurse -Force
        Aviso "$nombre existia y era distinto: respaldo en $respaldo"
    }
    New-Item -ItemType Directory -Force -Path (Split-Path $destino) | Out-Null
    Copy-Item $origen $destino -Recurse -Force
    Get-ChildItem $destino -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
    Ok "$nombre instalado"
}
foreach ($s in Get-ChildItem (Join-Path $repo "claude\skills") -Directory) {
    Copiar-Carpeta $s.FullName (Join-Path $ClaudeDir "skills\$($s.Name)") "skill $($s.Name)"
}
New-Item -ItemType Directory -Force -Path (Join-Path $ClaudeDir "agents") | Out-Null
foreach ($a in Get-ChildItem (Join-Path $repo "claude\agents") -Filter *.md) {
    $dest = Join-Path $ClaudeDir "agents\$($a.Name)"
    if ((Test-Path $dest) -and ((Get-FileHash $dest).Hash -eq (Get-FileHash $a.FullName).Hash)) { Ok "agente $($a.BaseName) sin cambios"; continue }
    if (Test-Path $dest) { New-Item -ItemType Directory -Force -Path $respaldo | Out-Null; Copy-Item $dest (Join-Path $respaldo $a.Name); Aviso "agente $($a.BaseName) existia: respaldado" }
    Copy-Item $a.FullName $dest -Force
    Ok "agente $($a.BaseName) instalado"
}

if ($SoloArchivos) { Write-Host "`nListo (solo archivos)."; exit }

# ---------- 4. Playwright MCP ----------
Paso "4/6 Playwright (MCP de usuario)"
if ($SinPlaywright) { Aviso "Omitido (-SinPlaywright)" }
else {
    $claude = Get-Command claude -ErrorAction SilentlyContinue
    $claudeExe = if ($claude) { $claude.Source } else {
        Get-ChildItem "$env:USERPROFILE\.vscode\extensions" -Filter claude.exe -Recurse -ErrorAction SilentlyContinue | Select-Object -Last 1 -ExpandProperty FullName
    }
    $yaEsta = (Get-Content -Raw (Join-Path $env:USERPROFILE ".claude.json") -ErrorAction SilentlyContinue) -match '"playwright"'
    if ($yaEsta) { Ok "El MCP playwright ya esta registrado" }
    elseif ($claudeExe) {
        & $claudeExe mcp add playwright -s user -- npx -y "@playwright/mcp@0.0.83" --browser chrome --user-data-dir (Join-Path $KitHome "navegador")
        Ok "MCP playwright registrado (requiere Google Chrome instalado)"
    } else {
        Aviso "No encontre el CLI de claude. Ejecuta tu mismo:"
        Write-Host "   claude mcp add playwright -s user -- npx -y @playwright/mcp@0.0.83 --browser chrome --user-data-dir `"$(Join-Path $KitHome 'navegador')`""
    }
}

# ---------- 5. HyperFrames (terceros) ----------
Paso "5/6 HyperFrames (animaciones; software de terceros)"
if ($InstalarHyperFrames) {
    npx -y skills add heygen-com/hyperframes -g -y -a claude-code -s hyperframes -s hyperframes-cli -s hyperframes-registry -s media-use --copy
    Ok "HyperFrames instalado"
} else {
    Aviso "Omitido. Para animaciones (mapas, titulos) instalalo con: instalar.ps1 -InstalarHyperFrames"
}

# ---------- 6. Verificacion ----------
Paso "6/6 Verificacion"
& powershell -NoProfile -ExecutionPolicy Bypass -File $verificar
Generar-Howto
Write-Host "`nSiguiente paso: crea tu primer proyecto con claude\skills\viajero\scripts\nuevo_proyecto.ps1 (ver docs\HOWTO.md)."
