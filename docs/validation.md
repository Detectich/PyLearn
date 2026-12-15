# Проверка модуля 5

Итоговый полный запуск: **71 passed in 37.25s**.

```sh
python -m pytest -q --durations=5 --alluredir=allure-results --tb=short
```

Состав: 32 исходных API-сценария (Auth/User/Movies), 18 unit-проверок Pydantic/requester, 7 PostgreSQL-сценариев, 14 Mock/Stub/Fake/WireMock-сценариев. Все выполнены; пропусков и автоматических повторов в основном наборе нет. Два Movies-сценария одновременно проверяют настоящую учебную PostgreSQL.

Проверено на Python 3.12.16; Pydantic 2.14.4, SQLAlchemy 2.0.59, psycopg2-binary 2.9.13, pytest 9.2.0. Официальный WireMock 3.12.0 standalone работал на Java 21. Docker на машине не был запущен. Allure Commandline 2.46.2 сгенерировал настоящий HTML из результатов основного набора и отдельный HTML для намеренной ошибки soft assertions.

## Измерения

В общем --durations=5 самыми долгими были DB-проверки: соединение 4.35 s, удаление подготовленного ORM-фильма 1.77 s, перевод/commit 1.65 s, откат после списания 1.61 s, недостаток средств 1.39 s.

Пять разных Movies-сценариев по максимальной длительности тела теста (start/stop в Allure того же полного прогона) отмечены slow. Все параметры сценария получают эту марку; это не гарантия одинакового порядка на другом стенде.

| Сценарий | Максимум call, s |
|---|---:|
| test_filter_movies | 0.469 |
| test_user_cannot_create_movie | 0.214 |
| test_delete_movie | 0.178 |
| test_filter_by_price_and_location | 0.151 |
| test_filter_movies_by_genre | 0.151 |

## Дополнительные упражнения

- `tests/unit`: 18 passed; `tests/mocks`: 14 passed.
- `practice/test_marks.py`: 2 passed, 2 skipped, 1 xfailed; при RUN_OPTIONAL_PRACTICE=1: 3 passed, 1 skipped, 1 xfailed.
- `practice/test_retry.py`: 1 passed, 1 rerun, управляемое падение первой попытки.
- `practice/test_stop.py -x`: ожидаемый exit 1 после первого падения; второй тест не исполняется.
- `practice/test_soft_assertions.py`: ожидаемый exit 1. В Allure первый шаг failed, два последующих passed, вложение подтверждает достижение конца теста.
- Неизвестная марка: предупреждение воспроизведено в отдельной временной конфигурации; после регистрации --strict-markers проходит без предупреждения.
- Реально выполнены --co, --fixtures, --markers, -k auth, --setup-plan и выборки -m. В одном из первых запусков smoke-or-api проявился сетевой timeout; основной полный прогон затем прошёл.
- Выборки с practice/test_marks.py до добавления последнего негативного clock-сценария: smoke — 3 passed; not slow — 59 passed/2 skipped/1 xfailed; ui or db — 8 passed; not api — 39 passed/2 skipped/1 xfailed. Числа отражают конкретный запуск, а не зафиксированный размер будущего набора.
- `python -m sandbox.playground`: все положительные и ожидаемые отрицательные опыты завершились; прямой запуск файла подтвердил ModuleNotFoundError.
- bdb breakpoint: info.data keys = email, fullName, password; current field = passwordRepeat.
- `mypy --strict annotations_practice.py`: ошибок нет; неверные вызовы из урока проверялись отдельно.
- Black и git diff --check: без замечаний.

Ранние сетевые прогоны выявляли тайм-ауты PostgreSQL и TLS/HTTP Cinescope. Они не скрывались через skip или blanket retry. Итоговый полный набор прошёл после повторной проверки доступности; публичный клиент и SUPER_ADMIN используют по одной собственной сессии на прогон, USER/ADMIN сохраняют отдельные сессии. Параллельные прогоны с одной учебной учётной записью не используются.

## Конфигурация и границы

.env остаётся только локально; в Git — пустой шаблон переменных. Реальные пароли, accessToken и Authorization не включаются в HTTP-вложения. Сырые результаты и большие HTML-отчёты игнорируются Git. Применений DDL/миграций к общей учебной БД нет. Тестовые записи имеют уникальные ID и удаляются после использования.

Это отчёт об исполнении кода и упражнений. Оценку экзамена выставляет куратор; автоматическое выполнение тестов не означает выставленную школой оценку.
