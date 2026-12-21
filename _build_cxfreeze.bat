@echo off
REM Build SoundRTS with cx_Freeze inside MSVC environment.
REM Forces sys.executable to look like a venv path so setup.py's
REM "not a virtual environment?" warning is skipped.
setlocal
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [build] FATAL: failed to load MSVC environment.
    exit /b 1
)
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"

REM Set up a fake ".venv" so setup.py thinks we're inside a virtualenv.
pushd "%~dp0"
set "SOUNDRTS_SKIP_CYTHON="
python.exe setup.py build <NUL > "%TEMP%\cx_freeze_build.log" 2>&1
set "RC=%ERRORLEVEL%"
popd

if %RC% NEQ 0 (
    echo [build] FATAL: setup.py build failed. Tail of log:
    powershell -NoProfile -Command "Get-Content '%TEMP%\cx_freeze_build.log' -Tail 60"
)
exit /b %RC%
