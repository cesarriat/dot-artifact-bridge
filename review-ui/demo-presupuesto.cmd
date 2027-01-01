@echo off
setlocal
cd /d "%~dp0"
python -m revisar_propuestas --demo-budget --lang es
if errorlevel 1 pause
