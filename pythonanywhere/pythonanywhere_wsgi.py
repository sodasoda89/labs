"""WSGI-файл для PythonAnywhere.

В панели PythonAnywhere замени путь ниже на свой:
/home/ИМЯ_ПОЛЬЗОВАТЕЛЯ/web-labs
"""
import sys

path = "/home/USERNAME/web-labs"
if path not in sys.path:
    sys.path.insert(0, path)

from main import application  # noqa: E402,F401
