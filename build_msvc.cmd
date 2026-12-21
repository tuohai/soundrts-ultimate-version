@echo off
REM build_msvc.cmd - Compile SoundRTS Cython extensions on Windows.
REM
REM Requires:
REM   - Visual Studio 2022 Community (or Build Tools) with the "Desktop
REM     development with C++" workload.  This script auto-detects the
REM     Community install at:
REM       C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat
REM     For other SKUs (BuildTools, Enterprise, Professional) pass the
REM     install path as the first arg, e.g.
REM       build_msvc.cmd C:\BuildTools
REM   - Python 3.12 with Cython 3.x (pip install -r requirements-build.txt).
REM
REM Output: soundrts\**\*.pyd built in-place (same as
REM `python setup_cython.py build_ext --inplace`).
REM
REM Usage: build_msvc.cmd            (auto-detect Community 2022)
REM        build_msvc.cmd C:\BuildTools
setlocal
set "VCVARS_DIR=%~1"
if "%VCVARS_DIR%"=="" set "VCVARS_DIR=C:\Program Files\Microsoft Visual Studio\2022\Community"
call "%VCVARS_DIR%\VC\Auxiliary\Build\vcvars64.bat" >nul
if errorlevel 1 (
    echo [build_msvc.cmd] vcvars64 failed for "%VCVARS_DIR%"
    exit /b 1
)
REM Let distutils auto-detect MSVC from the freshly seeded environment.
set DISTUTILS_USE_SDK=
python setup_cython.py build_ext --inplace
exit /b %errorlevel%
