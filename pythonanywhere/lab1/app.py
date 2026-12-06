"""Flask-приложение лабораторной работы № 1 (вариант 20).

Запуск:
    python app.py
Приложение доступно по адресу http://127.0.0.1:5000/
"""

from __future__ import annotations

import os
import random
import uuid
from pathlib import Path

from flask import Flask, render_template, request, session, url_for
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

from .image_shift import make_color_histogram, shift_by_rings

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
GENERATED_DIR = BASE_DIR / "static" / "generated"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "bmp", "gif", "webp"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 МБ
MAX_SHIFT = 5000

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)
for folder in (UPLOAD_DIR, GENERATED_DIR):
    (folder / ".gitkeep").touch(exist_ok=True)

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "lab1-web-dev-key")


def _new_captcha() -> str:
    """Простая арифметическая капча без внешних сервисов."""
    a = random.randint(2, 9)
    b = random.randint(2, 9)
    session["captcha_answer"] = str(a + b)
    return f"Сколько будет {a} + {b}?"


def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _render_result(image_path: Path, shift: int, original_name: str, source: str = "upload"):
    """Обрабатывает изображение и собирает данные для страницы результата."""
    with Image.open(image_path) as image:
        image.load()
        original = image.convert("RGB")
        width, height = original.size
        processed, rings = shift_by_rings(original, shift)

    token = uuid.uuid4().hex
    original_name_safe = secure_filename(original_name) or "image.png"
    original_file = f"{token}_source.png"
    processed_file = f"{token}_result.png"
    histogram_file = f"{token}_histogram.png"

    original.save(GENERATED_DIR / original_file)
    processed.save(GENERATED_DIR / processed_file)
    make_color_histogram(original, GENERATED_DIR / histogram_file)

    return {
        "original_url": url_for("static", filename=f"generated/{original_file}"),
        "processed_url": url_for("static", filename=f"generated/{processed_file}"),
        "histogram_url": url_for("static", filename=f"generated/{histogram_file}"),
        "original_name": original_name_safe,
        "width": width,
        "height": height,
        "shift": shift,
        "rings": len(rings),
        "inner_shift": rings[-1]["shift"] if rings else 0,
        "source": source,
    }


def _render_index(error: str | None = None, shift: str = "35", status: int = 200):
    return (
        render_template(
            "index.html",
            error=error,
            shift=shift,
            captcha_question=_new_captcha(),
        ),
        status,
    )


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        image = request.files.get("image")
        shift_raw = request.form.get("shift", "").strip()
        captcha = request.form.get("captcha", "").strip()
        expected_captcha = session.get("captcha_answer")

        if not expected_captcha or captcha != expected_captcha:
            return _render_index("Неверный ответ на проверку. Попробуйте ещё раз.", shift_raw, 400)
        session.pop("captcha_answer", None)

        if not image or not image.filename:
            return _render_index("Выберите изображение.", shift_raw, 400)
        if not _allowed(image.filename):
            return _render_index("Поддерживаются PNG, JPG, JPEG, BMP, GIF и WEBP.", shift_raw, 400)

        try:
            shift = int(shift_raw)
        except ValueError:
            return _render_index("Сдвиг должен быть целым числом.", shift_raw, 400)
        if shift < 0 or shift > MAX_SHIFT:
            return _render_index(f"Сдвиг должен быть от 0 до {MAX_SHIFT} пикселей.", shift_raw, 400)

        filename = secure_filename(image.filename)
        upload_path = UPLOAD_DIR / f"{uuid.uuid4().hex}_{filename}"
        image.save(upload_path)

        try:
            with Image.open(upload_path) as check:
                check.verify()
            result = _render_result(upload_path, shift, filename)
        except (UnidentifiedImageError, OSError):
            upload_path.unlink(missing_ok=True)
            return _render_index("Не удалось прочитать изображение.", shift_raw, 400)

        return render_template("result.html", **result)

    return _render_index()


@app.route("/demo")
def demo():
    sample_path = BASE_DIR / "static" / "sample.png"
    if not sample_path.exists():
        return "Демонстрационное изображение не найдено.", 404
    result = _render_result(sample_path, 35, "sample.png", source="demo")
    return render_template("result.html", **result)


@app.route("/health")
def health():
    return {"status": "ok"}


@app.errorhandler(413)
def too_large(_error):
    return _render_index("Файл больше 16 МБ.", "35", 413)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

