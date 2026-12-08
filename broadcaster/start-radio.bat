@echo off
chcp 65001 >nul
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 goto use_py
python radio.py
goto end
:use_py
py -3 radio.py
:end
pause
