@echo off
REM Abre o Laboratorio Virtual de Fisica no navegador (servidor local).
cd /d "%~dp0"
py servidor.py
if errorlevel 1 python servidor.py
pause
