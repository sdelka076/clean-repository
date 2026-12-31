# clean-repository — Python, ускоренный в машинный код

Ку! Проект переделан так, чтобы Python-код компилировался в **настоящий
машинный код**: Cython-ядра (`kernels.pyx`) собираются в нативное
расширение, а всё приложение упаковывается Nuitka в один `.exe`
(Windows) / бинарь (Linux) — интерпретатор пользователю не нужен.

## Что внутри

| файл | что делает |
|---|---|
| `main.py` | приложение + бенчмарк (`--bench`); тяжёлые места берёт из скомпилированных ядер, если они есть |
| `kernels.pyx` | горячие циклы с C-типами (`long long`, `double`, плоские C-массивы) — компилируются в машинный код |
| `build.py` | `python build.py --onefile` — собирает ядра и упаковывает всё в один файл в `dist/` |
| `build.bat` / `build.sh` | сборка в один клик (Windows / Linux-macOS) |
| `.github/workflows/build-exe.yml` | CI: собирает `windows-exe` и `linux-binary` артефакты на каждый push |

## Результаты замера (Linux, Python 3.11)

| нагрузка | чистый Python | Nuitka-only | Cython-ядра |
|---|---|---|---|
| fib(32) | 0.278s | 0.291s | **0.014s (19×)** |
| mandelbrot | 0.191s | 0.255s | **0.007s (28×)** |
| matmul(160) | 0.180s | 0.266s | **0.004s (46×)** |
| **итого бенч** | **0.71s** | 0.83s | **0.048s (~15×)** |

Честная оговорка: одна только Nuitka почти не ускоряет чистые циклы —
сгенерированный C всё равно вызывает CPython-API на каждую операцию
над объектами. Реальное ускорение дают **типизированные ядра на Cython**,
где цикл превращается в сырые C-операции над `int`/`double`.

## Сборка

```bash
pip install -r requirements.txt   # nuitka, Cython, setuptools
python build.py --onefile         # -> dist/app.exe (Windows) или dist/app (Linux)
./dist/app --bench                # проверка: checksum должен быть 28897018
# или одной командой:
./build.sh                        # Linux/macOS
build.bat                         # Windows
```

На Debian/Ubuntu для системного Python нужен пакет заголовков,
иначе Nuitka упадёт на поиске `Python.h`:
`sudo apt install python3-dev build-essential`

Готовый Windows `.exe` без локальной сборки: вкладка **Actions** →
последний запуск → артефакт `windows-exe`.

## Как ускорить СВОЙ скрипт

1. Найди горячий цикл (профайлер: `python -m cProfile main.py`).
2. Перенеси его в `kernels.pyx` как `cdef`-функцию с типами:
   ```cython
   cdef long long fib_c(long long n): ...   # рекурсия сразу в C-вызовах
   cdef double cr, ci                       # float — без PyObject
   cdef long long *a = <long long *>malloc(...)  # плоские массивы вместо list-of-list
   ```
3. В `main.py`: `from kernels import ...` (с fallback на чистый Python,
   как в демо — тогда `python main.py` работает и без компиляции).
4. `python build.py --onefile --entry твой_скрипт.py`

Для своих модулей рядом с точкой входа Nuitka подхватит их сама;
чужие пакеты можно докладывать флагами `--include-package=...` в `build.py`.
