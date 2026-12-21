@echo off
setlocal
echo [wrapper] Loading vcvars64...
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [wrapper] FATAL: vcvars64 failed
    exit /b 1
)
echo [wrapper] cl.exe in PATH:
where cl.exe
echo [wrapper] cl.exe version:
cl.exe 2>&1 | findstr /R "Microsoft"
echo [wrapper] Running build_cython + build_game
set "SOUNDRTS_SKIP_CYTHON="
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
python.exe setup_cython.py build_ext --inplace
if errorlevel 1 (
    echo [wrapper] FATAL: setup_cython failed
    exit /b 1
)
python.exe build_game.py %*
exit /b %errorlevel%
