@echo off
REM Build SoundRTS 1.5.1.0 with cx_Freeze + Cython.
REM Loads MSVC env from vcvars64, then runs setup.py build.

setlocal
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [build] FATAL: failed to load MSVC environment.
    exit /b 1
)

REM Force-enable Cython (override any ambient SKIP setting).
set "SOUNDRTS_SKIP_CYTHON="

REM Tell distutils/setuptools to use whatever compiler is already in the
REM PATH/INCLUDE/LIB environment from vcvars64 (i.e. MSVC cl.exe), so it
REM does NOT try to probe vswhere / registry for "Visual C++ 14.0".
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"

pushd "%~dp0"
.\.venv\Scripts\python.exe setup.py build
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
