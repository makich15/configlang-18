@echo off
setlocal
cd /d "%~dp0"
python -m pip install -r requirements.txt
if errorlevel 1 exit /b %ERRORLEVEL%
set "PYTHONPATH=%CD%\src"
python -m unittest discover -s tests -v
set "RESULT=%ERRORLEVEL%"
pause
exit /b %RESULT%
