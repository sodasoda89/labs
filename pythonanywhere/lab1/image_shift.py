"""Обработка изображения для лабораторной работы № 1 (вариант 20).

Вариант 20: сдвиг изображения по замкнутым прямоугольным контурам.
Каждый вложенный прямоугольный контур (рамка) сдвигается вдоль своего
периметра на заданное пользователем число пикселей. Для внутренних
контуров длина периметра меньше, поэтому сдвиг берётся по модулю периметра.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _ring_coordinates(top: int, left: int, bottom: int, right: int) -> list[tuple[int, int]]:
    """Возвращает координаты одного прямоугольного контура по часовой стрелке."""
    coords: list[tuple[int, int]] = []

    # верхняя сторона: слева направо
    for x in range(left, right + 1):
        coords.append((top, x))

    # правая сторона: сверху вниз, без верхнего угла
    for y in range(top + 1, bottom + 1):
        coords.append((y, right))

    # нижняя сторона: справа налево, без правого угла
    if bottom > top:
        for x in range(right - 1, left - 1, -1):
            coords.append((bottom, x))

    # левая сторона: снизу вверх, без нижнего и верхнего углов
    if right > left:
        for y in range(bottom - 1, top, -1):
            coords.append((y, left))

    return coords


def shift_by_rings(image: Image.Image, shift: int) -> tuple[Image.Image, list[dict[str, int]]]:
    """Сдвигает пиксели вдоль вложенных прямоугольных контуров.

    Параметры
    ---------
    image:
        Исходное изображение.
    shift:
        Желаемый сдвиг в пикселях. Для каждого контура применяется
        shift % длина_контура, поэтому сдвиг всегда остаётся циклическим.

    Возвращает
    ----------
    (new_image, rings)
        Новое изображение и сведения по каждому контуру: номер, периметр,
        фактический сдвиг.
    """
    if shift < 0:
        raise ValueError("Сдвиг не может быть отрицательным.")

    rgb = image.convert("RGB")
    pixels = np.array(rgb, dtype=np.uint8)
    height, width = pixels.shape[:2]

    top, left = 0, 0
    bottom, right = height - 1, width - 1
    ring_index = 0
    rings: list[dict[str, int]] = []

    while top <= bottom and left <= right:
        coords = _ring_coordinates(top, left, bottom, right)
        perimeter = len(coords)

        if perimeter:
            actual_shift = shift % perimeter
            if actual_shift:
                values = pixels[[y for y, _ in coords], [x for _, x in coords]]
                values = np.roll(values, actual_shift, axis=0)
                pixels[[y for y, _ in coords], [x for _, x in coords]] = values

            rings.append(
                {
                    "ring": ring_index + 1,
                    "perimeter": perimeter,
                    "shift": actual_shift,
                }
            )

        top += 1
        left += 1
        bottom -= 1
        right -= 1
        ring_index += 1

    return Image.fromarray(pixels, mode="RGB"), rings


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Подбирает шрифт с поддержкой кириллицы, иначе — стандартный."""
    candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path(r"C:\Windows\Fonts\segoeui.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            try:
                return ImageFont.truetype(str(path), size)
            except OSError:
                pass
    return ImageFont.load_default()


def make_color_histogram(image: Image.Image, output_path: str | Path) -> Path:
    """Строит график распределения цветов исходного изображения (R, G, B)."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rgb = np.array(image.convert("RGB"), dtype=np.uint8)
    channels = [
        ("R", rgb[:, :, 0], (220, 70, 70)),
        ("G", rgb[:, :, 1], (45, 150, 90)),
        ("B", rgb[:, :, 2], (60, 105, 210)),
    ]

    width, height = 1000, 360
    margin_left, margin_right = 70, 30
    margin_top, margin_bottom = 55, 55
    plot_width = width - margin_left - margin_right
    plot_height = height - margin_top - margin_bottom

    canvas = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(canvas)

    title_font = _font(20)
    label_font = _font(15)
    small_font = _font(13)

    draw.text((margin_left, 16), "Распределение цветов исходного изображения", fill=(35, 42, 52), font=title_font)
    draw.text((margin_left + 8, margin_top - 10), "Количество пикселей", fill=(90, 98, 108), font=small_font)

    # оси
    axis_color = (120, 128, 138)
    draw.line((margin_left, margin_top, margin_left, margin_top + plot_height), fill=axis_color, width=2)
    draw.line(
        (margin_left, margin_top + plot_height, margin_left + plot_width, margin_top + plot_height),
        fill=axis_color,
        width=2,
    )

    counts = []
    for _, data, _ in channels:
        hist = np.bincount(data.ravel(), minlength=256).astype(np.float64)
        counts.append(hist)
    max_count = max(float(hist.max()) for hist in counts) or 1.0

    for value in (0, 64, 128, 192, 255):
        x = margin_left + int(value / 255 * plot_width)
        draw.line((x, margin_top + plot_height, x, margin_top + plot_height + 5), fill=axis_color, width=1)
        draw.text((x - 8, margin_top + plot_height + 10), str(value), fill=(90, 98, 108), font=small_font)

    # горизонтальная сетка
    for i in range(5):
        y = margin_top + int(i / 4 * plot_height)
        draw.line((margin_left, y, margin_left + plot_width, y), fill=(232, 236, 241), width=1)

    for (name, _, color), hist in zip(channels, counts):
        points = []
        for i, count in enumerate(hist):
            x = margin_left + int(i / 255 * plot_width)
            y = margin_top + plot_height - int(count / max_count * plot_height)
            points.append((x, y))
        if len(points) > 1:
            draw.line(points, fill=color, width=2, joint="curve")

    # легенда
    legend_x = margin_left + plot_width - 185
    legend_y = margin_top + 8
    for i, (name, _, color) in enumerate(channels):
        y = legend_y + i * 22
        draw.line((legend_x, y + 8, legend_x + 24, y + 8), fill=color, width=4)
        draw.text((legend_x + 32, y), f"канал {name}", fill=(55, 62, 72), font=small_font)

    draw.text((margin_left + plot_width // 2 - 66, height - 30), "Яркость (0–255)", fill=(90, 98, 108), font=label_font)

    canvas.save(output_path)
    return output_path
