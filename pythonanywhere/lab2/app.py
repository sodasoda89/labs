"""Веб-сервис «Лотерея» — лабораторная работа № 2, вариант 20.

Запуск:
    python app.py
Swagger-документация: http://127.0.0.1:5001/apidocs/
"""

from __future__ import annotations

from datetime import date
from typing import Any

from flasgger import Swagger
from flask import Flask, jsonify, redirect, request

app = Flask(__name__)
app.config["JSON_AS_ASCII"] = False
app.json.ensure_ascii = False

swagger_template = {
    "swagger": "2.0",
    "info": {
        "title": "API «Лотерея»",
        "description": "Веб-сервис для учёта лотерей: CRUD, сортировка и статистика.",
        "version": "1.0.0",
    },
    "basePath": "/lab2",
    "schemes": ["http"],
    "definitions": {
        "Lottery": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "title": {"type": "string", "example": "Русское лото"},
                "draw_date": {"type": "string", "format": "date", "example": "2026-01-15"},
                "ticket_price": {"type": "number", "format": "float", "example": 150.0},
                "prize_fund": {"type": "number", "format": "float", "example": 10000000.0},
                "winners_count": {"type": "integer", "example": 12},
                "status": {
                    "type": "string",
                    "enum": ["запланирована", "идёт", "завершена", "отменена"],
                    "example": "завершена",
                },
            },
        },
        "LotteryInput": {
            "type": "object",
            "required": ["title", "draw_date", "ticket_price", "prize_fund", "winners_count", "status"],
            "properties": {
                "title": {"type": "string", "example": "Новая лотерея"},
                "draw_date": {"type": "string", "format": "date", "example": "2026-06-01"},
                "ticket_price": {"type": "number", "example": 200.0},
                "prize_fund": {"type": "number", "example": 5000000.0},
                "winners_count": {"type": "integer", "example": 25},
                "status": {
                    "type": "string",
                    "enum": ["запланирована", "идёт", "завершена", "отменена"],
                    "example": "запланирована",
                },
            },
        },
        "Error": {
            "type": "object",
            "properties": {"error": {"type": "string", "example": "Запись не найдена"}},
        },
        "Stats": {
            "type": "object",
            "properties": {
                "count": {"type": "integer", "example": 4},
                "numeric": {
                    "type": "object",
                    "additionalProperties": {
                        "type": "object",
                        "properties": {
                            "average": {"type": "number"},
                            "min": {"type": "number"},
                            "max": {"type": "number"},
                        },
                    },
                },
            },
        },
    },
}
swagger = Swagger(app, template=swagger_template)

STATUSES = ["запланирована", "идёт", "завершена", "отменена"]
FIELDS = ["title", "draw_date", "ticket_price", "prize_fund", "winners_count", "status"]
NUMERIC_FIELDS = ["id", "ticket_price", "prize_fund", "winners_count"]
SORT_FIELDS = ["id", *FIELDS]

LOTTERIES: list[dict[str, Any]] = [
    {
        "id": 1,
        "title": "Русское лото",
        "draw_date": "2026-01-15",
        "ticket_price": 150.0,
        "prize_fund": 10000000.0,
        "winners_count": 12,
        "status": "завершена",
    },
    {
        "id": 2,
        "title": "Спортлото 6 из 45",
        "draw_date": "2026-02-20",
        "ticket_price": 100.0,
        "prize_fund": 7500000.0,
        "winners_count": 8,
        "status": "завершена",
    },
    {
        "id": 3,
        "title": "Золотая подкова",
        "draw_date": "2026-06-01",
        "ticket_price": 250.0,
        "prize_fund": 3000000.0,
        "winners_count": 20,
        "status": "запланирована",
    },
    {
        "id": 4,
        "title": "Мечталлион",
        "draw_date": "2026-03-08",
        "ticket_price": 200.0,
        "prize_fund": 12000000.0,
        "winners_count": 5,
        "status": "идёт",
    },
]
NEXT_ID = 5


def _error(message: str, status: int = 400):
    return jsonify({"error": message}), status


def _validate(payload: Any, partial: bool = False) -> tuple[dict[str, Any], str | None]:
    if not isinstance(payload, dict):
        return {}, "Тело запроса должно быть JSON-объектом."

    unknown = set(payload) - set(FIELDS)
    if unknown:
        return {}, f"Неизвестные поля: {', '.join(sorted(unknown))}."

    result: dict[str, Any] = {}
    required = [] if partial else FIELDS
    for field in required:
        if field not in payload:
            return {}, f"Поле «{field}» обязательно."

    if "title" in payload:
        if not isinstance(payload["title"], str) or not payload["title"].strip():
            return {}, "Поле «title» должно быть непустой строкой."
        result["title"] = payload["title"].strip()

    if "draw_date" in payload:
        try:
            parsed = date.fromisoformat(str(payload["draw_date"]))
        except ValueError:
            return {}, "Поле «draw_date» должно быть датой в формате YYYY-MM-DD."
        result["draw_date"] = parsed.isoformat()

    if "ticket_price" in payload:
        value = payload["ticket_price"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
            return {}, "Поле «ticket_price» должно быть положительным числом."
        result["ticket_price"] = float(value)

    if "prize_fund" in payload:
        value = payload["prize_fund"]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            return {}, "Поле «prize_fund» должно быть неотрицательным числом."
        result["prize_fund"] = float(value)

    if "winners_count" in payload:
        value = payload["winners_count"]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            return {}, "Поле «winners_count» должно быть неотрицательным целым числом."
        result["winners_count"] = value

    if "status" in payload:
        if payload["status"] not in STATUSES:
            return {}, "Поле «status» должно быть одним из: " + ", ".join(STATUSES) + "."
        result["status"] = payload["status"]

    return result, None


def _find(item_id: int) -> dict[str, Any] | None:
    return next((item for item in LOTTERIES if item["id"] == item_id), None)


@app.route("/")
def index():
    """Перенаправляет на Swagger-документацию."""
    return redirect("/lab2/apidocs/")


@app.route("/health")
def health():
    """Проверка состояния сервиса."""
    return jsonify({"status": "ok"})


@app.route("/api/lotteries", methods=["GET"])
def list_lotteries():
    """Список лотерей с сортировкой по любому полю.
    ---
    tags:
      - lotteries
    parameters:
      - name: sort
        in: query
        type: string
        required: false
        default: id
        enum: [id, title, draw_date, ticket_price, prize_fund, winners_count, status]
        description: Поле сортировки
      - name: order
        in: query
        type: string
        required: false
        default: asc
        enum: [asc, desc]
        description: Направление сортировки
    responses:
      200:
        description: Список лотерей
        schema:
          type: array
          items:
            $ref: '#/definitions/Lottery'
      400:
        description: Неверное поле или направление сортировки
        schema:
          $ref: '#/definitions/Error'
    """
    sort = request.args.get("sort", "id")
    order = request.args.get("order", "asc").lower()
    if sort not in SORT_FIELDS:
        return _error(f"Неверное поле сортировки. Доступно: {', '.join(SORT_FIELDS)}.")
    if order not in {"asc", "desc"}:
        return _error("Параметр order должен быть asc или desc.")

    items = sorted(LOTTERIES, key=lambda item: item[sort], reverse=(order == "desc"))
    return jsonify(items)


@app.route("/api/lotteries/stats", methods=["GET"])
def lottery_stats():
    """Среднее, минимальное и максимальное значения по числовым полям.
    ---
    tags:
      - lotteries
    responses:
      200:
        description: Статистика по числовым полям
        schema:
          $ref: '#/definitions/Stats'
    """
    numeric: dict[str, dict[str, float]] = {}
    for field in NUMERIC_FIELDS:
        values = [float(item[field]) for item in LOTTERIES]
        numeric[field] = {
            "average": sum(values) / len(values) if values else 0,
            "min": min(values) if values else 0,
            "max": max(values) if values else 0,
        }
    return jsonify({"count": len(LOTTERIES), "numeric": numeric})


@app.route("/api/lotteries", methods=["POST"])
def create_lottery():
    """Добавить лотерею.
    ---
    tags:
      - lotteries
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/LotteryInput'
    responses:
      201:
        description: Запись создана
        schema:
          $ref: '#/definitions/Lottery'
      400:
        description: Ошибка валидации
        schema:
          $ref: '#/definitions/Error'
    """
    global NEXT_ID
    data, error = _validate(request.get_json(silent=True))
    if error:
        return _error(error)

    item = {"id": NEXT_ID, **data}
    NEXT_ID += 1
    LOTTERIES.append(item)
    return jsonify(item), 201


@app.route("/api/lotteries/<int:item_id>", methods=["GET"])
def get_lottery(item_id: int):
    """Получить лотерею по id.
    ---
    tags:
      - lotteries
    parameters:
      - name: item_id
        in: path
        type: integer
        required: true
    responses:
      200:
        description: Запись
        schema:
          $ref: '#/definitions/Lottery'
      404:
        description: Не найдено
        schema:
          $ref: '#/definitions/Error'
    """
    item = _find(item_id)
    if item is None:
        return _error("Запись не найдена.", 404)
    return jsonify(item)


@app.route("/api/lotteries/<int:item_id>", methods=["PUT"])
def update_lottery(item_id: int):
    """Обновить лотерею по id (можно передать часть полей).
    ---
    tags:
      - lotteries
    parameters:
      - name: item_id
        in: path
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/LotteryInput'
    responses:
      200:
        description: Обновлённая запись
        schema:
          $ref: '#/definitions/Lottery'
      400:
        description: Ошибка валидации
        schema:
          $ref: '#/definitions/Error'
      404:
        description: Не найдено
        schema:
          $ref: '#/definitions/Error'
    """
    item = _find(item_id)
    if item is None:
        return _error("Запись не найдена.", 404)
    data, error = _validate(request.get_json(silent=True), partial=True)
    if error:
        return _error(error)
    item.update(data)
    return jsonify(item)


@app.route("/api/lotteries/<int:item_id>", methods=["DELETE"])
def delete_lottery(item_id: int):
    """Удалить лотерею по id.
    ---
    tags:
      - lotteries
    parameters:
      - name: item_id
        in: path
        type: integer
        required: true
    responses:
      204:
        description: Запись удалена
      404:
        description: Не найдено
        schema:
          $ref: '#/definitions/Error'
    """
    item = _find(item_id)
    if item is None:
        return _error("Запись не найдена.", 404)
    LOTTERIES.remove(item)
    return "", 204


@app.errorhandler(404)
def not_found(_error_obj):
    return _error("Маршрут не найден.", 404)


@app.errorhandler(405)
def method_not_allowed(_error_obj):
    return _error("Метод не разрешён для этого маршрута.", 405)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)

