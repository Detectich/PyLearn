# Cinescope

Учебный проект: клиенты Auth, User и Movies, HTTP-обёртка, генератор данных и интеграционные тесты.

## Запуск

Требуется Python 3.12 или новее и доступ к учебному стенду Cinescope:

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

В `.env` задайте `CINESCOPE_EMAIL` и `CINESCOPE_PASSWORD` учебного **SUPER_ADMIN** из урока либо `CINESCOPE_TOKEN` с этой ролью. Токен имеет приоритет над парой email/password. Адреса сервисов настраиваются через `AUTH_URL` и `MOVIES_URL`. Переменные окружения имеют приоритет над `.env`. Настоящий `.env` исключён из Git; `.env.example` содержит только шаблон.

```sh
python -m pytest -q                    # весь проект
python -m pytest -q tests/movies       # Movies API
python -m pytest -q tests/test_users.py
```

Без реквизитов SUPER_ADMIN можно запустить тесты регистрации, входа и своего профиля: `python -m pytest -q tests/test_auth.py`. Для фильтрации по жанру на стенде нужны как минимум два существующих жанра. Тесты создают уникальных пользователей и фильмы, затем удаляют созданные записи. Удаление чужих данных не используется.

## Экзамен модуля 4

`MoviesApi` поддерживает список, чтение, создание, изменение и удаление фильмов. Тесты проверяют CRUD, пагинацию, фильтры, ошибки валидации, дубликат названия и отсутствующие записи. Ожидаемые HTTP-статусы проверяются в `CustomRequester`, поэтому тесты проверяют содержимое ответа и изменения состояния.

## Практика урока 659: роли и параметризация

[Урок Coconut School](https://coconutschool.ru/courses/2/modules/55/lessons/659).

- `User` хранит роль, идентификатор, реквизиты и свой `ApiManager`; `creds` возвращает пару для входа. Пароль исключён из строкового представления объекта.
- `user_session` создаёт независимые сессии и закрывает их при завершении теста, в том числе при ошибке.
- `super_admin`, `common_user` и `admin_user` предоставляют разные роли. `ADMIN` создаётся как отдельный пользователь; роль назначается через `PATCH /user/{id}` согласно текущему Swagger. Роль проверяется по ответу входа.
- Прежние тесты Movies используют `super_admin` для изменений и отдельную публичную сессию для чтения. `USER` получает `403` при создании фильма; те же данные успешно создаются супер администратором.
- Удаление параметризовано по USER (`403`), ADMIN (`403`) и SUPER_ADMIN (`200`). После отказа фильм остаётся неизменным, после удаления чтение возвращает `404`.
- Фильтры цены, города, публикации и жанра проверяются с читаемыми `ids`, подходящими и исключаемыми записями. Проверяются граничные значения цены и оба значения публикации.
- Тесты User проверяют чтение созданного пользователя по ID и email и независимость сессий разных ролей.

Особенности текущего стенда: `minPrice` должен быть строго меньше `maxPrice`. Для ADMIN запрос `/user/me` возвращает `403` вопреки описанию Swagger; в проверке независимости сессий ADMIN читает свой профиль через разрешённый `/user/{id}`. Ожидания удаления фильмов соответствуют документации: доступ есть только у SUPER_ADMIN.

## Практика аннотаций

В `annotations_practice.py` выполнены все шесть упражнений: `multiply`, `sum_numbers`, `find_user` с `Optional[str]`, `process_input` с `Union[int, str]`, отдельный учебный класс `User(name, age)` с `greet` и дополнительный `get_even_numbers`. Этот учебный класс находится в своём модуле; для API используется `entities.user.User`.

```sh
python annotations_practice.py
python -m pip install -r requirements-dev.txt
python -m mypy --strict annotations_practice.py
```

Для проверки предупреждений IDE попробуйте такие неверные вызовы в отдельном файле:

```python
from annotations_practice import User, find_user, get_even_numbers, multiply, process_input, sum_numbers

multiply("2", "3")
sum_numbers(["one", "two", "three"])
find_user("1")
process_input(1.5)
User("Артем", "25")
get_even_numbers(["two"])
```

Эти примеры проверены через mypy: он выдаёт ошибки типов аргументов и элементов списка. Сам `annotations_practice.py` проходит строгую проверку. Аннотации не выполняют автоматическую проверку типов во время исполнения: например, Python может умножить строку на целое число, хотя это нарушает объявленный контракт `multiply`.

## Вся практика и экзамен модуля 5

[Карта упражнений и результаты опытов](docs/module5_practice.md), [100 ответов на теоретические вопросы](docs/exam_module5.md), [журнал проверок](docs/validation.md).

[Повторная сверка требований, исправления и незавершённые шаги сдачи](docs/module5_audit.md).

Дополнительно нужны реквизиты учебной PostgreSQL в `.env` (`DB_MOVIES_*`) и официальный WireMock 3.12.0. Для WireMock можно использовать Docker:

```sh
docker run --rm -p 127.0.0.1:8080:8080 wiremock/wiremock:3.12.0
# В .env: WIREMOCK_URL=http://127.0.0.1:8080
```

Или скачайте [официальный standalone JAR](https://wiremock.org/docs/standalone/java-jar/) и задайте `WIREMOCK_JAR` и `JAVA_BIN` (Java 17+). При пустом WIREMOCK_URL fixture запускает JAR на свободном локальном порту и завершает процесс после тестов. Пароли и JAR в Git не добавляются.

```sh
python -m pytest -q tests/unit                         # без внешних сервисов
python -m pytest -q tests/mocks -m 'not wiremock'       # FakeAPI поднимаются автоматически
python -m pytest -q tests/mocks                        # включая настоящий WireMock
python -m pytest -q tests/database                     # настоящая учебная PostgreSQL
python -m sandbox.playground
python -m practice.inspect_validator
python -m pytest -q --alluredir=allure-results --durations=5
```

Для HTML нужен отдельный **Allure Commandline 2** (проверено с 2.46.2 и Java 21): `allure generate allure-results --clean -o allure-report`, затем `allure open allure-report`. Вариант установки через npm: `npm install --save-dev allure-commandline@2.46.2`, запуск через `npx allure`. Python-плагин сам HTML не генерирует.

Намеренные падения и skip/xfail/retry находятся в `practice/`, вне стандартного набора `tests/`. Команды и ожидаемые коды возврата описаны в журнале практики. Основные тесты не имеют автоматических повторов. Для сетевого запуска требуются доступные Cinescope/PostgreSQL; ошибки инфраструктуры не превращаются в skip.

Локальные сервисы можно запустить вручную: `python -m test_services.service_what_is_today` (16002) и `python -m test_services.service_fake_worldclockapi` (16001). Тесты используют свободные loopback-порты и фиксированное время.
