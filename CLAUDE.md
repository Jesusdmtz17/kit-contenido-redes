# Kit de contenido para redes sociales y edición de video

Este repositorio es un kit que se instala en `~\.claude` (skills y agentes) más unas herramientas en
`%USERPROFILE%\.kit-contenido`. No es un proyecto de código para modificar salvo que la persona lo pida.

- Si la persona pide **instalar** el kit: sigue `INSTALAR.md` al pie de la letra (avisa tamaños de descarga antes de
  descargar, pide confirmación para software de terceros, verifica al final).
- Si pide **usarlo**: guíala con `docs/HOWTO.md` y crea su carpeta de proyecto con `nuevo_proyecto.ps1`.
- Fuente de verdad: `claude/` (lo que se instala). Si editas un skill, edita aquí y reinstala con `instalar.ps1`.
- Nunca agregues datos personales (nombres, cuentas, metas, fotos, voces) al repositorio: eso vive en la carpeta
  `marca/` del proyecto de cada persona.
- Scripts de PowerShell: invócalos con `powershell -NoProfile -ExecutionPolicy Bypass -File <script>` (la política de
  ejecución de Windows suele bloquearlos), y guárdalos con codificación UTF-8 con BOM.
