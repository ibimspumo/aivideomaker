@echo off
setlocal
set "vs="
set "PATH=%ProgramFiles(x86)%\Microsoft Visual Studio\Installer;%PATH%"
for /f "usebackq tokens=*" %%i in (`vswhere.exe -latest -products * -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath`) do set "vs=%%i"
if not defined vs echo Install Visual Studio Build Tools with Desktop development for C++.
if not defined vs exit /b 1
call "%vs%\VC\Auxiliary\Build\vcvars64.bat" || exit /b 1
cd /d "%~dp0..\..\output\native" || exit /b 1
cl /nologo /O2 /c /Iglad\include glad\src\gl.c || exit /b 1
cl /nologo /std:c++17 /O2 /EHsc /LD /Iglad\include ..\..\engine\native\renderer.cpp gl.obj /Fe:renderer.dll
