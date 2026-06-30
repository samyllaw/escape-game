@echo off
echo Instalando dependencias...
pip install -r requirements.txt
echo Gerando executavel...
pyinstaller --onefile --windowed --name SamysEscapeGame main.py
echo.
echo Pronto! Verifique a pasta dist.
pause
