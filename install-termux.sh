#!/usr/bin/env bash
# Установка и сборка в Termux (Android, ARM).
# Запуск из папки репозитория:  chmod +x install-termux.sh && ./install-termux.sh
# Готовые .exe/x86_64-бинари с GitHub Actions на телефоне НЕ запустятся —
# телефон собирает всё сам, под свой ARM-процессор.
set -e
cd "$(dirname "$0")"

if ! command -v pkg >/dev/null 2>&1; then
    echo "Ошибка: это не Termux (нет команды pkg). Запускай внутри приложения Termux." >&2
    exit 1
fi

echo "==> Ставлю пакеты: python, git, компилятор и зависимости Nuitka для Android"
pkg update -y
# patchelf/ccache/binutils/ldd/termux-elf-cleaner — список из документации Nuitka для Android
pkg install -y python git build-essential patchelf ccache binutils ldd termux-elf-cleaner

echo "==> Ставлю Python-зависимости (Cython на Termux соберётся из исходников, это минуты)"
# ВНИМАНИЕ: pip в Termux пакетный — 'pip install -U pip' запрещён и не нужен.
python -m pip install -r requirements.txt \
    || python -m pip install --break-system-packages -r requirements.txt

echo "==> Собираю Cython-ядра в машинный код (kernels.pyx -> .so)"
python setup.py build_ext --inplace

echo "==> Проверка: быстрый Python с ядрами"
python main.py --bench

echo "==> Собираю самостоятельный бинарь Nuitka (--standalone надёжнее --onefile на Android)"
python build.py --name app

echo "==> Проверка бинаря"
./dist/main.dist/app --bench

echo
echo "Готово! Запуск:  ./dist/main.dist/app --bench"
echo "Или просто быстрый вариант без бинаря:  python main.py --bench"
