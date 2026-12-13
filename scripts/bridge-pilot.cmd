@echo off
setlocal
pushd "%~dp0.." || exit /b 1
if /I "%~1"=="setup" goto setup
if not exist ".venv-bridge\Scripts\python.exe" goto usage
set "PYTHONUTF8=1"
set "DATA=%LOCALAPPDATA%\DotArtifactBridge\pilot-v07"
if not defined LOCALAPPDATA goto usage
if /I "%~1"=="test" goto test
if /I "%~1"=="consumer" goto consumer
for %%A in (serve status pending approve approve-notify reject) do if "%~1"=="%%A" goto run
:usage
echo bridge-pilot.cmd setup ^| test ^| serve ^| consumer ^| status ^| pending ^| approve ID ^| approve-notify ID ^| reject ID
popd
exit /b 2
:setup
py -3.12 -m venv .venv-bridge || goto fail
".venv-bridge\Scripts\python.exe" -m pip install -e ".[test]"
goto done
:test
".venv-bridge\Scripts\python.exe" -I scripts\test_pilot.py
goto done
:consumer
".venv-bridge\Scripts\python.exe" -m dot_artifact_bridge.pilot_http --directory "%DATA%"
goto done
:run
if "%~2"=="" (
  ".venv-bridge\Scripts\python.exe" -m dot_artifact_bridge.publication_pilot --directory "%DATA%" "%~1"
) else (
  ".venv-bridge\Scripts\python.exe" -m dot_artifact_bridge.publication_pilot --directory "%DATA%" "%~1" "%~2"
)
:done
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
:fail
popd
exit /b 1
