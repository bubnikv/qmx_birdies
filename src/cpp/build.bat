@echo off
for /f "usebackq delims=" %%i in (`"%ProgramFiles(x86)%\Microsoft Visual Studio\Installer\vswhere.exe" -latest -products * -property installationPath`) do call "%%i\VC\Auxiliary\Build\vcvars64.bat" >nul
cd /d %~dp0
cl /nologo /O2 /W4 /std:c++17 /EHsc run_file.cpp BirdieSuppressor.cpp /Fe:run_file.exe && if exist tests.cpp cl /nologo /O2 /W4 /std:c++17 /EHsc tests.cpp BirdieSuppressor.cpp /Fe:tests.exe
