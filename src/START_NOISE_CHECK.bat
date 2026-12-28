@echo off
setlocal
title QMX noise check
cd /d "%~dp0"
if not exist qmx_noise_check.py goto notunpacked
if not exist qmx_birdie_check.py goto notunpacked
set PY=
py -3 -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=py -3
if not defined PY python -c "import sys; sys.exit(sys.version_info<(3,10))" >nul 2>nul && set PY=python
if not defined PY goto nopython
if exist qmx_python\ready.txt goto run
echo First start: getting three helper packages from the internet. This takes a minute or two.
%PY% -m venv qmx_python || goto nopackages
qmx_python\Scripts\python.exe -m pip install --quiet --disable-pip-version-check numpy pyserial sounddevice || goto nopackages
echo ok>qmx_python\ready.txt
:run
qmx_python\Scripts\python.exe qmx_noise_check.py %*
goto end
:notunpacked
echo The files are still inside the ZIP file. Please close this window,
echo right-click the ZIP file, choose "Extract All", and start again from the new folder.
goto end
:nopython
echo Python is missing or too old. Please do step 1 of the guide, then start this file again.
goto end
:nopackages
echo The helper packages could not be installed. Is the computer connected to the internet?
echo Please send a photo of this window if it happens again.
:end
echo.
pause
