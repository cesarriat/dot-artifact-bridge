@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo Dot Artifact Bridge - synthetic local MCP / MCP local de prueba
echo Installs Python dependencies in a private environment. No tunnel or API keys.
echo Use a standard account. / Ejecuta sin permisos de administrador.
echo 1. Codex CLI
echo 2. Claude Code
echo 3. Prepare only / Solo preparar
echo 4. Cancel / Cancelar
choice /c 1234 /n /m "Select / Elegir: "
if errorlevel 4 goto cancel
if errorlevel 3 (set "CLIENT=prepare") else if errorlevel 2 (set "CLIENT=claude") else if errorlevel 1 (set "CLIENT=codex") else goto cancel
for %%P in ("py -3.12" "py -3" "python") do (
  %%~P -I -c "import sys; sys.exit(sys.version_info < (3,12))" >nul 2>&1
  if not errorlevel 1 (
    set "PY=%%~P"
    goto launch
  )
)
echo Python 3.12+ required. / Instala Python 3.12 o superior.
pause
popd
exit /b 2
:launch
%PY% -I scripts\setup_bridge.py --client %CLIENT%
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" echo Check Python 3.12+, network and selected CLI. / Verifique Python, red y cliente.
pause
popd
exit /b %RC%
:cancel
popd
exit /b 0
