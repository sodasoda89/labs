# Лабораторная работа № 2

**Дисциплина:** «Разработка веб-сервисов для научных и прикладных задач»  
**Вариант:** 20  
**Предметная область:** лотерея.

## Что делает сервис

REST API для учёта лотерей. Модель содержит 7 полей:

- `id` — числовой идентификатор;
- `title` — название лотереи (строка);
- `draw_date` — дата розыгрыша;
- `ticket_price` — цена билета;
- `prize_fund` — призовой фонд;
- `winners_count` — количество победителей;
- `status` — статус (строка).

Возможности:

- список записей с сортировкой по любому полю (`sort`, `order`);
- получение записи по id;
- добавление записи;
- обновление записи по id;
- удаление записи по id;
- статистика по числовым полям: среднее, минимум, максимум;
- Swagger-документация.

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

- API: <http://127.0.0.1:5001/api/lotteries>
- Swagger: <http://127.0.0.1:5001/apidocs/>
- Проверка: <http://127.0.0.1:5001/health>

## Примеры запросов

```bash
curl http://127.0.0.1:5001/api/lotteries
curl "http://127.0.0.1:5001/api/lotteries?sort=ticket_price&order=desc"
curl http://127.0.0.1:5001/api/lotteries/stats
curl -X POST http://127.0.0.1:5001/api/lotteries -H "Content-Type: application/json" -d "{\"title\":\"Новая лотерея\",\"draw_date\":\"2026-07-01\",\"ticket_price\":300,\"prize_fund\":1000000,\"winners_count\":3,\"status\":\"запланирована\"}"
curl -X PUT http://127.0.0.1:5001/api/lotteries/1 -H "Content-Type: application/json" -d "{\"status\":\"отменена\"}"
curl -X DELETE http://127.0.0.1:5001/api/lotteries/1
```

## Тесты

```bash
python -m unittest discover -s tests -v
```

## Деплой на PaaS

Для Timeweb Cloud App Platform:

- Путь до директории проекта: `/lab2`
- Команда сборки: `pip3 install --upgrade -r requirements.txt`
- Команда запуска: `gunicorn main:app --timeout 60 --bind 0.0.0.0:80`
- Переменные окружения не требуются.

Для Render: `Procfile` содержит команду `gunicorn app:app`, рядом лежит `render.yaml`.
