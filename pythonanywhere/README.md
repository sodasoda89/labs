# Бесплатный деплой на PythonAnywhere

Здесь обе лабораторные собраны в одно Flask-приложение:

- `/` — ЛР1 (загрузка изображения, капча, результат);
- `/lab2/` — API «Лотерея»;
- `/lab2/apidocs/` — Swagger ЛР2.

## 1. Регистрация

Создай бесплатный аккаунт на [pythonanywhere.com](https://www.pythonanywhere.com/).
Карта не нужна. Запомни имя пользователя — оно будет в адресе сайта.

## 2. Загрузи проект

Открой **Consoles → Bash** и выполни:

```bash
cd ~
git clone https://github.com/sodasoda89/labs.git
```

Если репозиторий уже клонирован, обнови его:

```bash
cd ~/labs
git pull
```

## 3. Создай виртуальное окружение

В том же консольном окне:

```bash
cd ~/labs/pythonanywhere
python3 -m venv .venv
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

## 4. Создай веб-приложение

В панели PythonAnywhere:

1. Открой **Web**.
2. Нажми **Add a new web app**.
3. Выбери **Manual configuration**.
4. Выбери ту же версию Python, что использовалась в консоли (например, Python 3.10 или 3.12).

После создания приложения заполни:

| Поле | Значение |
|---|---|
| Source code | `/home/ИМЯ_ПОЛЬЗОВАТЕЛЯ/labs/pythonanywhere` |
| Working directory | `/home/ИМЯ_ПОЛЬЗОВАТЕЛЯ/labs/pythonanywhere` |
| Virtualenv | `/home/ИМЯ_ПОЛЬЗОВАТЕЛЯ/labs/pythonanywhere/.venv` |

Вместо `ИМЯ_ПОЛЬЗОВАТЕЛЯ` подставь свой логин PythonAnywhere.

## 5. Настрой WSGI

В разделе **Web** нажми на ссылку **WSGI configuration file**.

Удали содержимое файла и вставь код ниже, заменив `ИМЯ_ПОЛЬЗОВАТЕЛЯ`:

```python
import sys

path = "/home/ИМЯ_ПОЛЬЗОВАТЕЛЯ/labs/pythonanywhere"
if path not in sys.path:
    sys.path.insert(0, path)

from main import application
```

Сохрани файл и нажми **Reload** на странице Web.

## 6. Проверка

- ЛР1: `https://ИМЯ_ПОЛЬЗОВАТЕЛЯ.pythonanywhere.com/`
- ЛР2 Swagger: `https://ИМЯ_ПОЛЬЗОВАТЕЛЯ.pythonanywhere.com/lab2/apidocs/`
- API: `https://ИМЯ_ПОЛЬЗОВАТЕЛЯ.pythonanywhere.com/lab2/api/lotteries`
- Проверка: `https://ИМЯ_ПОЛЬЗОВАТЕЛЯ.pythonanywhere.com/health`

## Возможные проблемы

- **502 / ошибка импорта** — проверь путь в WSGI и виртуальное окружение.
- **ModuleNotFoundError** — выполни `.venv/bin/pip install -r requirements.txt` ещё раз.
- **Не открывается Swagger** — проверь, что адрес заканчивается на `/lab2/apidocs/`.
- **Не сохраняются загруженные файлы** — на free-тарифе диск сохраняется, но при пересборке приложения файлы могут очищаться; для сдачи лабораторной это не критично.
