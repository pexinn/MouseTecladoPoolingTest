@echo off
chcp 65001 >nul
setlocal EnableExtensions
title Polling Rate Benchmark

set "SCRIPT=%~dp0polling_bench.py"

:find_python
set "PY_CMD="
where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
    if %ERRORLEVEL% EQU 0 set "PY_CMD=python"
)

if not defined PY_CMD (
    where py >nul 2>nul
    if %ERRORLEVEL% EQU 0 (
        py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
        if %ERRORLEVEL% EQU 0 set "PY_CMD=py -3"
    )
)

if not defined PY_CMD (
    for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
        if exist "%%D\python.exe" (
            "%%D\python.exe" -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
            if %ERRORLEVEL% EQU 0 set "PY_CMD="%%D\python.exe""
        )
    )
)

if defined PY_CMD (
    %PY_CMD% "%SCRIPT%"
    if %ERRORLEVEL% NEQ 0 pause
    exit /b %ERRORLEVEL%
)

:missing_python
echo.
echo ============================================================================
echo   Python 3.10+ nao encontrado / Python 3.10+ not found
echo ============================================================================
echo.
echo   PT-BR: Voce pode baixar o .exe pronto (sem Python) em Releases ou
echo          escolher uma opcao abaixo:
echo   EN:    You can download the ready-to-run .exe (no Python needed) from
echo          Releases, or choose an option below:
echo.
echo   [1] Instalar Python 3.12 automaticamente via winget (recomendado)
echo       Install Python 3.12 automatically via winget (recommended)
echo.
echo   [2] Abrir pagina oficial de download (python.org/downloads)
echo       Open official download page (python.org/downloads)
echo.
echo   [3] Sair / Exit
echo.
choice /C 123 /N /M "Escolha / Choice [1-3]: "
if %ERRORLEVEL% EQU 3 exit /b 0
if %ERRORLEVEL% EQU 2 goto open_browser
if %ERRORLEVEL% EQU 1 goto install_winget

:install_winget
where winget >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [AVISO / WARN] winget nao encontrado neste Windows.
    echo Abrindo python.org/downloads no navegador...
    goto open_browser
)
echo.
echo Instalando Python 3.12 via winget... / Installing Python 3.12 via winget...
winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
echo.
echo Tentando iniciar o benchmark... / Launching benchmark...
goto find_python

:open_browser
start "" "https://www.python.org/downloads/"
echo.
echo IMPORTANTE / IMPORTANT:
echo   Marque a opcao "Add python.exe to PATH" na primeira tela do instalador!
echo   Check "Add python.exe to PATH" on the first screen of the installer!
echo.
echo Depois de instalar, execute run.bat novamente.
echo After installing, run run.bat again.
echo.
pause
exit /b 1
