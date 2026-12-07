@echo off
setlocal
cd /d "%~dp0"
echo PT2VHF Sat Tool - Construir instalador e portable (Windows 10/11 x64)
set TARGET=Win11-x64
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Build-Windows.ps1" -Target %TARGET%
if errorlevel 1 (
  echo ERRO: compilacao nao concluida.
) else (
  echo Consulte os dois arquivos em dist.
)
pause
