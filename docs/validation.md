# Проверка модуля 5

Повторный полный запуск после сверки и исправлений: **71 passed in 39.65s**.

Результаты сверки и оставшиеся шаги сдачи — в [аудите](module5_audit.md).

```sh
python -m pytest -q --durations=5 --alluredir=allure-results --tb=short
```

Состав: 32 исходных API-сценария (Auth/User/Movies), 18 unit-проверок Pydantic/requester, 7 PostgreSQL-сценариев, 14 Mock/Stub/Fake/WireMock-сценариев. Все выполнены; пропусков и автоматических повторов в основном наборе нет. Два Movies-сценария одновременно проверяют настоящую учебную PostgreSQL.

Проверено на Python 3.12.16; Pydantic 2.14.4, SQLAlchemy 2.0.59, psycopg2-binary 2.9.13, pytest 9.2.0. Официальный WireMock 3.12.0 standalone работал на Java 21. Docker на машине не был запущен. Allure Commandline 2.46.2 сгенерировал настоящий HTML из результатов основного набора и отдельный HTML для намеренной ошибки soft assertions.

## Измерения

В повторном общем прогоне `--durations=5` получены следующие пять самых долгих проверок. Именно эти **пять pytest cases** отмечены slow; марка у двух вариантов перевода задана через pytest.param, а не для всей параметризованной функции.

| Тест | call, s |
|---|---:|
| test_database_connection | 4.58 |
| test_delete_movie_prepared_in_database | 2.06 |
| test_accounts_transaction_template[commit] | 1.87 |
| test_accounts_transaction_template[mid-transfer-rollback] | 1.80 |
| test_movie_lifecycle_in_database | 1.78 |

После измерения изменены только slow-марки; `pytest --co -q -m slow` подтверждает ровно эти 5 из 71 cases. Это зафиксированный замер, а не обещание, что на другом запуске порядок не изменится. Прежняя разметка пяти Movies-функций была слишком широкой (13 параметризованных cases) и заменена.

## Дополнительные упражнения

- `tests/unit`: 18 passed; `tests/mocks`: 14 passed.
- `practice/test_marks.py`: 2 passed, 2 skipped, 1 xfailed; при RUN_OPTIONAL_PRACTICE=1: 3 passed, 1 skipped, 1 xfailed.
- `practice/test_retry.py`: 1 passed, 1 rerun, управляемое падение первой попытки.
- `practice/test_stop.py -x`: ожидаемый exit 1 после первого падения; второй тест не исполняется.
- `practice/test_soft_assertions.py`: ожидаемый exit 1. В Allure первый шаг failed, два последующих passed, вложение подтверждает достижение конца теста.
- Неизвестная марка: предупреждение воспроизведено в отдельной временной конфигурации; после регистрации --strict-markers проходит без предупреждения.
- Реально выполнены --co, --fixtures, --markers, -k auth, --setup-plan и выборки -m. В одном из первых запусков smoke-or-api проявился сетевой timeout; основной полный прогон затем прошёл.
- Повторный `python -m practice.run_checks` с настоящими сетевыми выборками завершился с exit 0. Все намеренные ошибки и предупреждения имели ожидаемый исход. Выборки с practice/test_marks.py:
  - `smoke tests practice/test_marks.py`: 3 passed, 73 deselected in 2.36s.
  - `smoke or api tests practice/test_marks.py`: 35 passed, 41 deselected in 23.73s.
  - `not slow tests practice/test_marks.py`: 68 passed, 2 skipped, 5 deselected, 1 xfailed in 28.38s.
  - `ui or db tests practice/test_marks.py`: 8 passed, 68 deselected in 19.15s.
  - `not api tests practice/test_marks.py`: 39 passed, 2 skipped, 34 deselected, 1 xfailed in 17.53s.

- `python -m sandbox.playground`: все положительные и ожидаемые отрицательные опыты завершились; прямой запуск файла подтвердил ModuleNotFoundError.
- bdb breakpoint: info.data keys = email, fullName, password; current field = passwordRepeat.
- `mypy --strict annotations_practice.py`: ошибок нет; неверные вызовы из урока проверялись отдельно.
- Black и git diff --check: без замечаний.

Ранние сетевые прогоны выявляли тайм-ауты PostgreSQL и TLS/HTTP Cinescope. Они не скрывались через skip или blanket retry. Итоговый полный набор прошёл после повторной проверки доступности; публичный клиент и SUPER_ADMIN используют по одной собственной сессии на прогон, USER/ADMIN сохраняют отдельные сессии. Параллельные прогоны с одной учебной учётной записью не используются.

## Конфигурация и границы

.env остаётся только локально; в Git — пустой шаблон переменных. Реальные пароли, accessToken и Authorization не включаются в HTTP-вложения. Сырые результаты и большие HTML-отчёты игнорируются Git. Применений DDL/миграций к общей учебной БД нет. Тестовые записи имеют уникальные ID и удаляются после использования.

Это отчёт об исполнении кода и упражнений. Оценку экзамена выставляет куратор; автоматическое выполнение тестов не означает выставленную школой оценку.
