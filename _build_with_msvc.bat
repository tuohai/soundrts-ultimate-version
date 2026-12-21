@echo off
REM Build SoundRTS with PyInstaller inside MSVC environment
setlocal
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [build] FATAL: failed to load MSVC environment.
    exit /b 1
)
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"
pushd "%~dp0"
python.exe build_game.py %*
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
