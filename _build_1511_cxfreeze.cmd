@echo off
setlocal
echo [wrapper-cx] Loading vcvars64...
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [wrapper-cx] FATAL: vcvars64 failed
    exit /b 1
)
echo [wrapper-cx] cl.exe:
where cl.exe
set "SOUNDRTS_SKIP_CYTHON="
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
echo [wrapper-cx] running cx_Freeze build
".venv\Scripts\python.exe" setup.py build <NUL > "%TEMP%\cx_1511_build.log" 2>&1
set "RC=%ERRORLEVEL%"
if %RC% NEQ 0 (
    echo [wrapper-cx] FATAL: setup.py build failed. Tail of log:
    powershell -NoProfile -Command "Get-Content '%TEMP%\cx_1511_build.log' -Tail 80"
)
exit /b %RC%
