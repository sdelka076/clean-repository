"""Сборка Cython-расширения kernels.pyx в нативный модуль.

    python setup.py build_ext --inplace

build.py вызывает это автоматически перед упаковкой в Nuitka.
"""
import sys

from Cython.Build import cythonize
from setuptools import Extension, setup

if not __name__ == "__main__":
    sys.exit("этот файл запускают, а не импортируют")

setup(
    ext_modules=cythonize(
        [Extension("kernels", ["kernels.pyx"])],
        language_level=3,
    ),
)
