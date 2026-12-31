# cython: language_level=3, boundscheck=False, wraparound=False
"""Типизированные ядра на Cython.

Циклы компилируются в НАСТОЯЩИЙ машинный код с сырыми
C-типами (long long / double / int, плоские C-массивы) —
без Python-объектов на каждой итерации. Отсюда ускорение
в десятки раз против чистого Python.
"""

from libc.stdlib cimport malloc, free, calloc


cdef long long fib_c(long long n):
    if n < 2:
        return n
    return fib_c(n - 1) + fib_c(n - 2)


def fib(n):
    return fib_c(<long long>n)


def mandelbrot(int width=400, int height=200, int max_iter=100):
    cdef long long total = 0
    cdef double cr, ci, zr, zi, tmp
    cdef int x, y, it
    for y in range(height):
        ci = 1.5 * y / height - 0.75
        for x in range(width):
            cr = 1.5 * x / width - 2.0
            zr = 0.0
            zi = 0.0
            it = 0
            while zr * zr + zi * zi <= 4.0 and it < max_iter:
                tmp = zr * zr - zi * zi + cr
                zi = 2.0 * zr * zi + ci
                zr = tmp
                it += 1
            total += it
    return total


def matmul(int n=160):
    cdef long long *a = <long long *>malloc(sizeof(long long) * <size_t>n * n)
    cdef long long *b = <long long *>malloc(sizeof(long long) * <size_t>n * n)
    cdef long long *c = <long long *>calloc(<size_t>n * n, sizeof(long long))
    cdef int i, j, k
    cdef long long aik, total = 0
    for i in range(n):
        for j in range(n):
            a[i * n + j] = (i * n + j) % 7
            b[i * n + j] = (i + j) % 5
    for i in range(n):
        for k in range(n):
            aik = a[i * n + k]
            for j in range(n):
                c[i * n + j] += aik * b[k * n + j]
    for i in range(n * n):
        total += c[i]
    free(a)
    free(b)
    free(c)
    return total
