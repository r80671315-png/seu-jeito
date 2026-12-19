@echo off
cd /d "%~dp0"
python painel.py --abrir || py painel.py --abrir
pause
