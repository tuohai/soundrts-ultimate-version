@echo off
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
echo --- env ---
echo VSINSTALLDIR=%VSINSTALLDIR%
echo VCToolsInstallDir=%VCToolsInstallDir%
echo --- python sees ---
.\.venv\Scripts\python.exe -c "import os;print('INCLUDE=',os.environ.get('INCLUDE',''));print('LIB=',os.environ.get('LIB',''));print('PATH includes cl.exe?', any('MSVC' in p for p in os.environ.get('PATH','').split(';')))"
