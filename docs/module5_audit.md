# Повторная сверка модуля 5 и экзамена

Предыдущее утверждение «всё выполнено» было слишком категоричным. Повторная сверка обнаружила недоработки в учебных примерах и оформлении результатов; ниже отделены проверенный код и незавершённые шаги сдачи.

## Что исправлено при сверке

1. DB-сценарий фильма теперь сравнивает **все десять полей ORM** с API: id, name, price, description, image_url, location, published, rating, genre_id, created_at. Дата API приводится к UTC без tzinfo в соответствии с фактическим типом столбца PostgreSQL.
2. Подготовка и очистка учебных счетов оформлены отдельными Allure-шагами; cleanup находится в finally и удаляет только счета конкретного теста.
3. Демонстрация soft assertions теперь действительно вызывает **AuthApi с мокированным HTTP** и валидирует RegisterUserResponse. Неверное имя даёт failed-шаг, а последующие проверки email/ролей выполняются.
4. Опыт strict Pydantic дополнен явной проверкой пяти ошибок: две пары location/createdAt и дополнительная числовая строка price во втором фильме.
5. Slow-разметка исправлена: раньше пять Movies-функций давали 13 cases и выбирались по отдельным call-длительностям Allure. Теперь отмечены ровно пять cases из общего `pytest --durations=5`, включая только нужные варианты перевода.

6. Песочница теперь явно выводит три варианта model_dump_json (обычный, exclude_unset, exclude_none) и input_value/допустимые значения для ошибочных roles. В логах пароли скрыты.

## Поурочная сверка

| Урок | Требования | Доказательства в репозитории |
|---|---|---|
| 659: роли | USER/ADMIN/SUPER_ADMIN, самостоятельные сессии, подготовка пользователей и cleanup, ограничения создания/удаления | constants/roles.py, entities/user.py, tests/conftest.py, tests/test_users.py, tests/movies/test_movies.py |
| 659: параметризация | Читаемые ids, права удаления по трём ролям, фильтры цены/городов/публикации/жанров | test_delete_movie, test_filter_movies, test_filter_movies_by_genre |
| 659: аннотации | Все шесть функций/классов, Optional/Union, ошибочные вызовы отдельно | annotations_practice.py, README; строгая проверка mypy успешна |
| 654: команды pytest | Сборка, fixtures/markers, auth-поиск, durations, setup-plan, остановка -x | practice/run_checks.py; журнал запусков и validation.md |
| 654: марки | skip, обе ветки skipif, strict xfail, usefixtures/явная fixture, пользовательские марки и предупреждение неизвестной марки | practice/test_marks.py, test_stop.py, test_retry.py, pytest.ini; временная конфигурация в run_checks |
| 654: пять slow | Пять конкретных cases по фактическому общему измерению | tests/database/test_database.py; `pytest --co -m slow` собирает 5/71 |
| 656: пользователь | TestUser/RegisterUserResponse, validators, ограничения, fixtures-модели, BaseModel/dict в requester, ошибки до HTTP | models/base_models.py, data/user_data.py, tests/conftest.py, tests/test_auth.py, tests/test_users.py, tests/unit |
| 656: вложенные модели | Страница фильмов, Genre, отзывы/автор, missing/type/extra/strict, Optional-вариант, JSON roundtrip | sandbox/, models/movie_models.py, tests/unit/test_pydantic.py |
| 656: опыты | Enum/Python/JSON, unset/None, model_copy, порядок полей, настоящий breakpoint, решения пункта 10.1 | tests/unit/test_pydantic.py, practice/inspect_validator.py, module5_practice.md |
| 658: подключение | SQLAlchemy + psycopg2, env, общая Base, реальная схема и безопасные параметры SQL | resources/, db_models/, db_requester/, docs/database_examples.sql |
| 658: данные | Собственный пользователь, ORM/параметризованный SQL, фильм API → DB → удаление, стабильное удаление с подготовкой ORM | tests/database/test_database.py, conftest.py, DBHelper |
| 658: транзакции | Успех, недостаток средств, искусственная ошибка после списания, commit/rollback, проверка новой сессией и cleanup | transfer_money и три test_accounts_transaction_template |
| 657: зависимости | TodayIsHoliday, фиксированные даты, Mock и проверка вызова, Stub, работающий Fake HTTP API, ошибки зависимости/схемы | test_services/, models/clock_models.py, tests/mocks/ |
| 657: WireMock | Настоящий официальный сервер 3.12.0, погода 25, часы 8 марта, проверка вызова, удаление своих mappings | fixtures wiremock_url/wiremock_mapping и два wiremock-теста; инструкция JAR/Docker в README |
| 655: Allure | Метаданные Movies, шаги запросов и DB-транзакций, вложения без паролей/токенов, реальный HTML | tests/movies/, custom_requester/, utils/reporting.py, tests/database/ |
| 655: soft assertions/retry | Намеренно ошибочное имя не прерывает другие проверки; управляемый повтор первой неудачной попытки | practice/test_soft_assertions.py, test_retry.py; примеры вне стандартного testpaths=tests |

## Пять программных критериев экзамена

| Критерий | Результат |
|---|---|
| Pytest-марки на Movies | Выполнено: api/movies/integration/regression, slow по замеру в общем наборе |
| Allure на тестах | Выполнено: epic/feature/story/title/description/severity/owner/tag/link и шаги |
| Хотя бы одна параметризация Movies | Выполнено: права, фильтры, жанры, ошибки, отсутствующий фильм |
| Хотя бы одна проверка Movies в БД | Выполнено: два живых API/DB-сценария |
| Pydantic для /movies, действительно используемый в тестах | Выполнено: checked_page вызывает MoviesPage.model_validate для всего ответа |

Теория: пересчитаны **100 ответов** — Pydantic 26, БД 25, Mock/Stub/Fake 25, Allure 24. Ответы содержат уточнения для Pydantic 2 и ссылки на первичную документацию.

## Результаты исполнения

Повторный полный прогон после содержательных исправлений: **71 passed in 39.65s**, без skip и автоматических повторов основного набора. Реальные Cinescope, PostgreSQL и официальный WireMock использованы. После замера скорректированы только slow-марки; сборка выделяет ровно пять измеренных cases. Подробные длительности — в [validation.md](validation.md).

Изолированный проверяющий сценарий `python -m practice.run_checks --offline` завершился с exit 0: команды сборки, обе ветки skipif, xfail, -x, retry, намеренный soft-failure и предупреждение неизвестной марки дали ожидаемые исходы. Offline-режим только собирает сетевые выборки; он не выдаётся за их исполнение.

Затем полностью выполнен `python -m practice.run_checks` **без --offline**, также с exit 0: auth и все пять сетевых выборок марок исполнены, а не только собраны. Точные итоги выборок записаны в validation.md.

Allure создаёт настоящий HTML. JSON результатов отдельно проверяется: основной набор зелёный, демонстрация soft assertions имеет один намеренный failed и успешные шаги после него. HTML открыт и проверен в браузере: видны 71 успешный тест, подробности отката транзакции и демонстрация soft assertions с ошибкой имени и последующими шагами.

## Статус сдачи

- **Экзамен отправлен через раздел «Практика» Coconut School.** Подтверждение интерфейса: «Домашка отправлена куратору на проверку», статус «ожидает проверки». Передана ссылка https://github.com/Detectich/PyLearn/pull/3.
- **Рабочая конфигурация `.env` передана куратору в авторизованном ответе к домашке.** Форма не поддерживает прикрепление файлов, поэтому отправлено полное содержимое рабочего файла с указанием сохранить его как `.env`. После отправки проверено наличие всех 9 строк конфигурации в сохранённом ответе. В публичном GitHub по-прежнему только `.env.example`; пароли не публикуются.
- **Ручная работа в SQL-IDE выполнена 18.12.2026 через CloudBeaver Community 26.3.0, браузерную IDE от DBeaver.** Изучены таблицы, типы и пять внешних ключей; через SQL Editor исполнены SELECT/JOIN/GROUP BY/WHERE/ORDER BY, через Generate SQL сгенерирован SELECT для movies, выполнена read-only транзакция с ROLLBACK. Это работа в интерфейсе; настольный DBeaver не использовался. [Запросы и фактические результаты](manual_sql_practice.md).
- После восстановления браузера заново открыты задания всех шести уроков модуля и экзамена, вложенные разделы раскрыты. Сверка программных критериев теперь подтверждена исходными страницами, а не только сохранённым перечнем.
- Оценка/приёмка экзамена куратором не получена. Успешные тесты подтверждают исполнение кода, но не факт сдачи курса.

Программная часть, теория и ручная практика выполнены; ссылка на PR и рабочая конфигурация переданы куратору. Приёмка/оценка экзамена пока ожидается.
