"""Сборка Python -> машинный код (.exe на Windows / бинарь на Linux/macOS).

Использование:
    python build.py                 # standalone-сборка (папка + exe внутри)
    python build.py --onefile       # один самодостаточный .exe / бинарь
    python build.py --entry app.py --name myapp --onefile

Требуется:  pip install nuitka
Nuitka компилирует Python в C, а C — в нативный машинный код
под твою ОС и процессор. Интерпретатор пользователю не нужен.
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Windows-консоль (cp1252) падает на кириллице в print — принудительно UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Python -> native binary (Nuitka)")
    parser.add_argument("--entry", default="main.py", help="точка входа (по умолчанию main.py)")
    parser.add_argument("--name", default=None, help="имя файла результата")
    parser.add_argument("--onefile", action="store_true", help="один файл вместо папки")
    parser.add_argument("--output-dir", default="dist", help="куда положить результат")
    parser.add_argument("--skip-ext", action="store_true", help="не собирать Cython-ядра (kernels.pyx)")
    args = parser.parse_args()

    if shutil.which("gcc") is None and sys.platform != "win32" and shutil.which("cc") is None and shutil.which("clang") is None:
        print("ВНИМАНИЕ: не найден C-компилятор (gcc/clang). Nuitka не соберёт бинарь.", file=sys.stderr)

    try:
        import nuitka  # noqa: F401
        import Cython  # noqa: F401
        import setuptools  # noqa: F401
    except ImportError:
        print("Ставлю зависимости (nuitka, Cython, setuptools) ...")
        _pip = [sys.executable, "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")]
        if subprocess.run(_pip).returncode != 0:
            # externally-managed окружения (Debian/Termux и т.п.)
            subprocess.run(_pip[:-2] + ["--break-system-packages"] + _pip[-2:], check=True)

    # 1) Cython-ядра -> нативное расширение (.so / .pyd) рядом с main.py.
    #    Именно оно даёт главный прирост скорости (сырые C-циклы).
    if not args.skip_ext and (ROOT / "kernels.pyx").is_file():
        print("Собираю Cython-ядра в машинный код (kernels.pyx -> extension) ...")
        r = subprocess.run(
            [sys.executable, "setup.py", "build_ext", "--inplace"], cwd=ROOT
        )
        if r.returncode != 0:
            print("Ошибка сборки Cython-расширения", file=sys.stderr)
            return r.returncode

    entry = ROOT / args.entry
    if not entry.is_file():
        print(f"Ошибка: не найден входной файл {entry}", file=sys.stderr)
        return 1

    cmd = [
        sys.executable, "-m", "nuitka",
        "--standalone",                    # бинарь + все зависимости рядом
        "--assume-yes-for-downloads",      # сам скачает C-компилятор на Windows, если нет
        "--lto=yes",                       # link-time optimization: быстрее код
        "--jobs=" + str(__import__("os").cpu_count() or 4),
        "--output-dir=" + str(ROOT / args.output_dir),
        "--python-flag=-OO",               # без docstring/assert — меньше и быстрее
        "--remove-output",                 # убрать промежуточный .c/.o мусор
    ]
    # Termux/Android: статическая libpython там обычно нет — линковать shared.
    _is_termux = "com.termux" in sys.executable or bool(__import__("os").environ.get("TERMUX_VERSION"))
    if _is_termux:
        cmd.append("--static-libpython=no")
    if (ROOT / "kernels.pyx").is_file() and not args.skip_ext:
        cmd.append("--include-module=kernels")  # забрать .so/.pyd с ядрами в бинарь
    if args.onefile:
        cmd.append("--onefile")            # всё в ОДИН .exe
    if args.name:
        cmd.append("--output-filename=" + args.name)
    cmd.append(str(entry))

    print("+", " ".join(cmd))
    result = subprocess.run(cmd, cwd=ROOT)
    if result.returncode == 0:
        out = ROOT / args.output_dir
        print(f"\nГотово. Результат в {out}:")
        for p in sorted(out.rglob("*")):
            if p.is_file():
                print(f"  {p.relative_to(ROOT)}  ({p.stat().st_size / 1e6:.1f} MB)")
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
