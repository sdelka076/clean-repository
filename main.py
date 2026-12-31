"""Демо-приложение: тяжёлые чистые циклы на Python.

Именно такие места сильнее всего ускоряются после компиляции
в машинный код (Nuitka: Python -> C -> native binary).
Запуск:  python main.py [--bench]
"""

import sys
import time

# Windows-консоль (cp1252) падает на кириллице в print — принудительно UTF-8.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def fib(n: int) -> int:
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


def sieve_primes(limit: int) -> int:
    is_prime = bytearray(b"\x01") * (limit + 1)
    is_prime[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if is_prime[i]:
            step = i
            start = i * i
            is_prime[start:limit + 1:step] = b"\x00" * ((limit - start) // step + 1)
    return sum(is_prime)


def mandelbrot(width: int = 400, height: int = 200, max_iter: int = 100) -> int:
    total = 0
    for y in range(height):
        ci = 1.5 * y / height - 0.75
        for x in range(width):
            cr = 1.5 * x / width - 2.0
            zr, zi = 0.0, 0.0
            it = 0
            while zr * zr + zi * zi <= 4.0 and it < max_iter:
                zr, zi = zr * zr - zi * zi + cr, 2.0 * zr * zi + ci
                it += 1
            total += it
    return total


def matmul(n: int = 160) -> int:
    a = [[(i * n + j) % 7 for j in range(n)] for i in range(n)]
    b = [[(i + j) % 5 for j in range(n)] for i in range(n)]
    c = [[0] * n for _ in range(n)]
    for i in range(n):
        ci = c[i]
        ai = a[i]
        for k in range(n):
            aik = ai[k]
            bk = b[k]
            for j in range(n):
                ci[j] += aik * bk[j]
    return sum(sum(row) for row in c)


try:
    import kernels  # скомпилированные Cython-ядра (машинный код)
    _fast_fib, _fast_mandelbrot, _fast_matmul = kernels.fib, kernels.mandelbrot, kernels.matmul
    _IMPL = "Cython-ядра (машинный код)"
except ImportError:
    _fast_fib, _fast_mandelbrot, _fast_matmul = fib, mandelbrot, matmul
    _IMPL = "чистый Python"

WORKLOADS = [
    ("fib(32)          — рекурсия", lambda: _fast_fib(32)),
    ("sieve(2_000_000) — простые", lambda: sieve_primes(2_000_000)),
    ("mandelbrot       — циклы+float", _fast_mandelbrot),
    ("matmul(160)      — матрицы", _fast_matmul),
]


def run_bench() -> int:
    print(f"реализация: {_IMPL}")
    print(f"{'нагрузка':38} {'время':>9}  результат")
    print("-" * 70)
    grand_total_checksum = 0
    start_all = time.perf_counter()
    for name, fn in WORKLOADS:
        t0 = time.perf_counter()
        result = fn()
        dt = time.perf_counter() - t0
        grand_total_checksum += result
        print(f"{name:38} {dt:8.3f}s  {result}")
    print("-" * 70)
    print(f"ИТОГО: {time.perf_counter() - start_all:.3f}s   checksum={grand_total_checksum}")
    return grand_total_checksum


def main() -> int:
    if "--bench" in sys.argv or len(sys.argv) == 1:
        run_bench()
    else:
        print(__doc__)
        print(f"Аргументы: {sys.argv[1:]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
