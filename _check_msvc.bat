@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul 2>&1
echo --- cl.exe ---
where cl.exe 2>&1
echo --- link.exe ---
where link.exe 2>&1
echo --- INCLUDE ---
echo %INCLUDE%
echo --- LIB ---
echo %LIB%
