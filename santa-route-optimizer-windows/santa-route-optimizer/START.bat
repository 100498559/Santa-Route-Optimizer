@echo off
setlocal
title Santa Route Optimizer - START
cd /d "%~dp0"
if not exist "launcher.py" goto notextracted
set "PY="
py -3.12 -c "import sys" >nul 2>&1 && set "PY=py -3.12"
if not defined PY python -c "import sys;sys.exit(sys.version_info[:2]!=(3,12))" >nul 2>&1 && set "PY=python"
if not defined PY if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set PY="%LocalAppData%\Programs\Python\Python312\python.exe"
if not defined PY goto nopython
%PY% launcher.py start
if errorlevel 1 goto failed
timeout /t 5 >nul
exit /b 0
:notextracted
echo Please extract the whole ZIP first (right-click it, Extract All), then run this file again.
goto failed
:nopython
echo Python 3.12 (64-bit) was not found.
echo Download it from https://www.python.org/downloads/windows/ and tick "Add python.exe to PATH".
:failed
echo.
pause
exit /b 1
