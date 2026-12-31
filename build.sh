#!/usr/bin/env bash
# Linux/macOS: собрать один бинарь в папке dist\
# Нужны: python3 и C-компилятор (gcc или clang)
set -e
cd "$(dirname "$0")"
python3 -m pip install -U nuitka
python3 build.py --onefile "$@"
