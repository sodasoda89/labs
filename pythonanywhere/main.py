"""Одна WSGI-точка входа для бесплатного PythonAnywhere.

ЛР1 доступна в корне, ЛР2 — по префиксу /lab2.
"""
from __future__ import annotations

from werkzeug.middleware.dispatcher import DispatcherMiddleware

from lab1.app import app as lab1_app
from lab2.app import app as lab2_app

application = DispatcherMiddleware(lab1_app, {"/lab2": lab2_app})

if __name__ == "__main__":
    from werkzeug.serving import run_simple

    run_simple("127.0.0.1", 5002, application, use_reloader=False)
