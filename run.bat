@echo off
chcp 65001 >nul
title Polling Rate Benchmark

where python >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    python "%~dp0polling_bench.py"
    if %ERRORLEVEL% NEQ 0 pause
    exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if %ERRORLEVEL% EQU 0 (
    py -3 "%~dp0polling_bench.py"
    if %ERRORLEVEL% NEQ 0 pause
    exit /b %ERRORLEVEL%
)

echo.
echo [ERRO] Python 3.10+ nao encontrado no PATH.
echo Baixe e instale em https://www.python.org/downloads/
echo (Marque a opcao "Add python.exe to PATH" durante a instalacao.)
echo.
pause
exit /b 1
