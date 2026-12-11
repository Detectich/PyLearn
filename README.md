# Cinescope

Учебный проект модуля 4. В `main` находятся HTTP-обёртка, клиенты Auth и User, менеджер API, генератор данных и тесты регистрации, входа и чтения профиля.

Для запуска установите зависимости командой `python -m pip install -r requirements.txt` и выполните `python -m pytest -q`. По умолчанию тесты создают учебных пользователей на стенде Cinescope. Переменная `AUTH_URL` позволяет выбрать другой стенд.

## Экзамен

Ветка `exam` добавляет клиент Movies и проверки CRUD, фильтрации и ошибочных запросов. Задайте `CINESCOPE_EMAIL` и `CINESCOPE_PASSWORD` для учебного SUPER_ADMIN или передайте `CINESCOPE_TOKEN`. Адрес сервиса фильмов задаётся через `MOVIES_URL`. Для запуска экзамена выполните `python -m pytest -q tests/movies`.
