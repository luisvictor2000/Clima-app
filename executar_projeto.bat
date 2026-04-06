@echo off
setlocal

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python nao foi encontrado no PATH.
    echo Instale o Python e marque a opcao "Add Python to PATH".
    pause
    exit /b 1
)

if exist "gui_clima.py" (
    echo Iniciando versao grafica...
    python "gui_clima.py"
) else if exist "clima.py" (
    echo Iniciando versao terminal...
    python "clima.py"
) else (
    echo Nenhum arquivo principal foi encontrado.
    echo Esperado: gui_clima.py ou clima.py
    pause
    exit /b 1
)

if errorlevel 1 (
    echo.
    echo O programa foi encerrado com erro.
)

pause
endlocal
