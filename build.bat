@echo off
rem Windows: собрать один .exe в папке dist\
rem Нужен только Python 3.11+ с https://www.python.org — C-компилятор Nuitka скачает сам.
cd /d %~dp0
py -m pip install -U nuitka
py build.py --onefile %*
pause
