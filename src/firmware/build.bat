@echo off
rem Builds a DLL for the Python tests on the PC. For the QMX compile birdie_avoid.c with arm-none-eabi-gcc -O2 -mcpu=cortex-m4 -mthumb
for /f "usebackq delims=" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -property installationPath`) do call "%%i\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
cd /d %~dp0
cl /nologo /O2 /W4 /LD birdie_avoid.c /Fe:birdie_avoid.dll /link /EXPORT:ba_cost /EXPORT:ba_choose_lo /EXPORT:ba_choose_pwm
