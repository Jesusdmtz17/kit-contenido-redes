<#
.SYNOPSIS
  Crea la carpeta de un proyecto de contenido con la estructura del kit (una carpeta por proyecto).
.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File nuevo_proyecto.ps1 -Nombre video-ejemplo
  powershell -NoProfile -ExecutionPolicy Bypass -File nuevo_proyecto.ps1 -Nombre otro-video -Destino D:\Contenido -MarcaDe D:\Contenido\2026-01-05-video-ejemplo
#>
param(
    [Parameter(Mandatory = $true)][string]$Nombre,
    [string]$Destino = (Join-Path ([Environment]::GetFolderPath("MyDocuments")) "Contenido"),
    [string]$MarcaDe,   # carpeta de otro proyecto de la que se copia marca\ (perfil, identidad, fuentes, LUTs...)
    [string]$Fecha = (Get-Date -Format "yyyy-MM-dd")
)
$ErrorActionPreference = "Stop"
$plantilla = Join-Path $PSScriptRoot "..\plantillas\proyecto"
if (-not (Test-Path $plantilla)) { throw "No encuentro la plantilla en $plantilla" }

$slug = ($Nombre.ToLower() -replace '[^a-z0-9]+', '-').Trim('-')
$proyecto = Join-Path $Destino "$Fecha-$slug"
if (Test-Path $proyecto) { throw "Ya existe $proyecto" }

New-Item -ItemType Directory -Force -Path $proyecto | Out-Null
Copy-Item -Path (Join-Path $plantilla "*") -Destination $proyecto -Recurse -Force
Copy-Item -Path (Join-Path $plantilla ".claude") -Destination $proyecto -Recurse -Force

foreach ($d in "brutos", "audios", "referencias", "trabajo", "salida") { New-Item -ItemType Directory -Force -Path (Join-Path $proyecto $d) | Out-Null }

if ($MarcaDe) {
    $origen = Join-Path $MarcaDe "marca"
    if (-not (Test-Path $origen)) { throw "No existe $origen" }
    Remove-Item -Recurse -Force (Join-Path $proyecto "marca")
    Copy-Item -Path $origen -Destination (Join-Path $proyecto "marca") -Recurse
    Write-Output "Marca copiada de $MarcaDe"
}

$ficha = Join-Path $proyecto "proyecto.md"
$texto = (Get-Content -Raw -Encoding UTF8 $ficha) -replace '\[nombre\]', $slug -replace '\[AAAA-MM-DD\]', $Fecha
[IO.File]::WriteAllText($ficha, $texto, (New-Object Text.UTF8Encoding($false)))

Write-Output "Proyecto creado: $proyecto"
Write-Output "Siguiente paso: abre Claude dentro de esa carpeta (cd `"$proyecto`"; claude) y di '/viajero nuevo video'."
