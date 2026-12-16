@echo off
setlocal
cd /d "%~dp0"

set PY=
python --version >nul 2>nul && set PY=python
if not defined PY if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not defined PY (
    echo Installing Python 3.12...
    curl -L -o py_setup.exe https://www.python.org/ftp/python/3.12.8/python-3.12.8-amd64.exe
    py_setup.exe /quiet InstallAllUsers=0 PrependPath=1 Include_test=0
    del py_setup.exe
    set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
)

if not exist venv\Scripts\python.exe (
    echo Creating environment...
    %PY% -m venv venv
    venv\Scripts\python -m pip install --upgrade pip
    venv\Scripts\python -m pip install PySide6 av numpy
)

venv\Scripts\python -c "import numpy" 2>nul || venv\Scripts\python -m pip install numpy

if not exist tools\platform-tools\adb.exe (
    echo Downloading adb...
    mkdir tools 2>nul
    curl -L -o tools\pt.zip https://dl.google.com/android/repository/platform-tools-latest-windows.zip
    tar -xf tools\pt.zip -C tools
    del tools\pt.zip
)

if not exist scrcpy-server.jar (
    echo Downloading scrcpy-server...
    curl -L -o scrcpy-server.jar https://github.com/Genymobile/scrcpy/releases/download/v3.1/scrcpy-server-v3.1
)

set PATH=%~dp0tools\platform-tools;%PATH%
adb start-server
powershell -NoProfile -Command "Get-Process | Where-Object {$_.Path -like '%~dp0venv\*'} | Stop-Process -Force" >nul 2>nul
adb forward --remove-all >nul 2>nul
del log.txt srv.log 2>nul

venv\Scripts\python mirror.py
if errorlevel 1 pause
