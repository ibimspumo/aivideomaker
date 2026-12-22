@echo off
setlocal
set "vs="
set "PATH=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer;%PATH%"
for /f "usebackq tokens=*" %%i in (`vswhere.exe -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "vs=%%i"
if not defined vs exit /b 1
call "%vs%\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cd /d "%~dp0..\.." || exit /b 1
if not exist output\cpp mkdir output\cpp
cl /nologo /std:c++17 /O2 /EHsc /LD experiments\cpp\runner.cpp /Fooutput\cpp\runner.obj /Feoutput\cpp\runner.dll /link /IMPLIB:output\cpp\runner.lib
