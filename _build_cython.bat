@echo off
setlocal EnableDelayedExpansion
set "__pf86=C:\Program Files (x86)"
set "__pf64=C:\Program Files"
set "ProgramFiles(x86)=!__pf86!"
set "ProgramW6432=!__pf64!"
call "!__pf86!\Microsoft Visual Studio\2022\BuildTools\VC\Auxiliary\Build\vcvars64.bat" >nul
".venv\Scripts\python.exe" setup_cython.py build_ext --inplace
exit /b %ERRORLEVEL%
