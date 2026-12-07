# Cinescope · Movies API

Экзамен по четвёртому модулю автотестирования. Интеграционные тесты на pytest обращаются к учебному стенду Cinescope. Они создают фильмы с уникальными именами и удаляют свои записи после проверки.

## Запуск в PowerShell

В каталоге проекта выполните команды для Python 3.10 или новее.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:CINESCOPE_EMAIL = Read-Host "Email учебного SUPER_ADMIN"
$env:CINESCOPE_PASSWORD = [System.Net.NetworkCredential]::new('', (Read-Host "Пароль" -AsSecureString)).Password
.\.venv\Scripts\python.exe -m pytest -q
```

Можно передать действующий токен через переменную окружения `CINESCOPE_TOKEN`. Для собственного стенда задайте `MOVIES_URL` и `AUTH_URL`. На стенде должен существовать хотя бы один жанр.

## Покрытие

| Операция | Что проверяют тесты |
| --- | --- |
| GET /movies | Пагинация, недопустимые параметры, выборка по цене, городу и жанру |
| POST /movies | Поля созданной записи, обязательное название, дубликат названия |
| GET /movies/{id} | Данные конкретного фильма, отзывы, отсутствие удалённой записи |
| PATCH /movies/{id} | Сохранение изменений, неверный город, отсутствующая запись |
| DELETE /movies/{id} | Ответ удаления, последующее чтение, повторное удаление |

Клиент и обёртка запросов находятся в `api.py`, генератор данных — в `data.py`, фикстуры и сценарии — в `tests/`. Спецификация сервиса доступна в [Swagger](https://api.dev-cinescope.coconutqa.ru/swagger).
