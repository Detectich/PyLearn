# Практика всего модуля 5

## Карта выполнения

| Урок | Реализация и проверка |
|---|---|
| [659: роли, параметризация, аннотации](https://coconutschool.ru/courses/2/modules/55/lessons/659) | entities/User, Roles, независимые сессии, фабрика USER/ADMIN/SUPER_ADMIN, разрешённые/запрещённые операции; параметризация фильтров/удаления; annotations_practice.py и mypy. |
| [654: pytest.mark](https://coconutschool.ru/courses/2/modules/55/lessons/654) | Зарегистрированные марки, фильтры, сборка/fixtures/setup-plan/durations; practice/test_marks.py, test_stop.py, test_retry.py. |
| [656: Pydantic](https://coconutschool.ru/courses/2/modules/55/lessons/656) | models, sandbox, 16 unit-сценариев, сериализация requester, модели в fixtures и API-тестах, настоящий breakpoint bdb. |
| [658: БД](https://coconutschool.ru/courses/2/modules/55/lessons/658) | SQLAlchemy/psycopg2, ORM актуальной схемы, DBHelper, 7 интеграционных сценариев, SQL-примеры, cleanup собственных строк. |
| [657: моки](https://coconutschool.ru/courses/2/modules/55/lessons/657) | TodayIsHoliday, Mock, Stub, Fake HTTP API, официальный WireMock 3.12.0: 14 сценариев. |
| [655: Allure/soft asserts](https://coconutschool.ru/courses/2/modules/55/lessons/655) | Метаданные/шаги Movies, безопасные HTTP-вложения, транзакции с шагами, pytest-check, отдельное намеренное падение и retry. |
| [660: экзамен](https://coconutschool.ru/courses/2/modules/55/lessons/660) | Movies маркированы, параметризованы, валидируют полную MoviesPage; два фильма проверяются в настоящей PostgreSQL. [100 ответов по теории](exam_module5.md). |

## Pydantic: результаты опытов

Раньше отдельные assert не обеспечивали проверку всех полей регистрации: UUID `id`, формата email, длины fullName, типов verified/banned, состава roles, createdAt. Теперь RegisterUserResponse проверяется непосредственно на ответе регистрации в fixture, а также на ответах User API. LoginResponse отдельно проверяет ответ входа. Одной схемы недостаточно для проверки значений: сравнения email, имени и ролей остаются в тестах.

TestUser содержит email, fullName, password/passwordRepeat (8–20), список Roles, verified/banned с default None. Requester принимает BaseModel и dict, сериализует JSON-совместимые значения с exclude_unset=True. POST /user имеет свой DTO: roles и passwordRepeat в него не отправляются; роль назначается PATCH. Неверные email/роли/пароли отвергаются до HTTP; для намеренно невалидного серверного запроса разрешён dict.

```sh
python -m sandbox.playground
python -m practice.inspect_validator
python -m pytest -q tests/unit
python sandbox/playground.py  # ожидаемый ModuleNotFoundError: запускать пакетом через -m
```

Песочница разбирает две записи 110/589: movies — list, элементы — Movie, genre — Genre; жанры «Анимация» и «Криминал», genre.id=None; автор вложенного review — Melissa Ellis. Ошибки содержат пути movies/1/price, movies/1/rating, reviews/0/rating и reviews/0/user/fullName. Пропущенный genre и имя автора дают missing. Только отдельный эксперимент OptionalGenreMovie допускает отсутствие жанра; основной контракт остаётся обязательным.

`model_dump()` сохраняет Enum и None; mode='json' выдаёт строки Enum/дат. exclude_unset убирает поля, которые не передавались; exclude_none убирает значения None. Это разные операции: default roles отсутствует в exclude_unset, если не был задан явно. Roundtrip JSON проверен. model_copy(update=...) НЕ валидирует изменение: неверный email сохраняется, повторная валидация dict обнаруживает ошибку.

При extra='ignore' дополнительные поля исчезают, allow сохраняет их в model_extra, forbid даёт extra_forbidden. Настройка только MoviesPage не ужесточает Movie; рабочие контракты наследуют ContractModel на каждом уровне. Проверены top-level totalRevenue и вложенные ageRating/isPromoted.

Строгий id отвергает '110' ровно одной ошибкой. Полный strict для двух Python-dict фильмов даёт четыре ошибки: строковые location и createdAt в каждом; числовая строка price добавляет ещё одну. JSON-валидация strict принимает соответствующие строки дат/Enum по правилам JSON-входа. Опыты выполняются на отдельных подклассах, без временного ослабления боевых контрактов.

Отладчик остановился в check_password_repeat: info.data содержит email, fullName, password, но ещё не passwordRepeat, roles, verified, banned. При переносе passwordRepeat перед password сравнивать не с чем: отрицательный пример ошибочно проходит. Реальная модель сохраняет правильный порядок и отвергает несовпадение.

В актуальном живом ответе регистрации banned уже присутствует. Исторический опыт с отсутствующим обязательным banned воспроизведён на синтетическом ответе: ValidationError/missing. Контракт живого сервиса не подгонялся под устаревшее описание урока.

### Решения по моделям (пункт 10.1)

- Редактирование фильма: отдельная PatchMovieRequest, все изменяемые поля имеют явные defaults; отправлять exclude_unset, чтобы не обнулять пропущенное. Для PUT потребуется контракт полной замены.
- Неиспользуемый totalRevenue: можно игнорировать в узкой модели клиента; контрактный тест полного ответа намеренно использует forbid, чтобы замечать изменения.
- Список жанров: отдельный GenreResponse с обязательными id/name; вложенный жанр фильма имеет другой контракт (id может отсутствовать).
- Невалидный запрос: dict либо отдельная negative payload factory, а не обход валидации позитивной модели.
- isEdited у review: если поле гарантировано контрактом — добавить обязательное bool; если реально опционально — Optional[bool]=None или версионированный ответ. Решение основывается на схеме API.

## Марки и команды

```sh
python -m pytest --co -q
python -m pytest --fixtures -q
python -m pytest --markers
python -m pytest -q -k auth
python -m pytest --setup-plan -q
python -m pytest -q --durations=5
python -m pytest -q -m smoke
python -m pytest -q -m 'smoke or api'
python -m pytest -q -m 'not slow'
python -m pytest -q -m 'ui or db'
python -m pytest -q -m 'not api'
python -m pytest -q practice/test_marks.py
RUN_OPTIONAL_PRACTICE=1 python -m pytest -q practice/test_marks.py
python -m pytest -q practice/test_stop.py -x       # ожидается exit 1, второй тест не запускается
python -m pytest -q practice/test_retry.py         # один rerun, затем pass
```

Сборка, список fixtures/markers, выбор auth и setup-plan выполнены. skip безусловен; skipif проверен при выключенной и включённой переменной; strict xfail подтверждает известное падение и обнаружит неожиданный успех. usefixtures и явный аргумент fixture одинаково подготавливают окружение. Ненужный аргумент скрывать через usefixtures удобно только если возвращаемое значение не требуется.

Неизвестная марка демонстрируется в TemporaryDirectory с отдельным pytest.ini: первый прогон выдаёт PytestUnknownMarkWarning, после регистрации второй проходит с --strict-markers без предупреждения. В проекте все марки зарегистрированы, --strict-markers включён постоянно.

Пять медленных pytest cases выбраны из общего --durations=5. Итоговое измерение записано в [результатах](validation.md). Для отдельных медленных вариантов параметризованного теста используется pytest.param(..., marks=pytest.mark.slow), поэтому -m slow собирает ровно пять cases. Марка не включает автоматические повторы и не меняет assertions.

## БД

Схема проверена через information_schema и pg_constraint до написания моделей. Movie.id/price/genre_id — INTEGER, image_url nullable, created_at timestamp without time zone; User.roles — ARRAY PostgreSQL ENUM Role. ORM не вызывает create_all/drop_all. Подключение ленивое; настройки/пароль только в .env, SQL-параметры скрыты. psycopg2 connection закрывается явно; SQLAlchemy Session откатывается и закрывается после теста.

DBHelper ищет пользователя по id/email, проверяет существование, создаёт/удаляет собственную запись, ищет фильм по id/name. SQL-инъекция строкой не превращается в запрос. [SQL-файл](database_examples.sql) содержит ручные SELECT, JOIN, ограничения и версию; его можно открыть в DBeaver/psql. Ручное упражнение выполнено через CloudBeaver Community 26.3.0, браузерную SQL-IDE от DBeaver: изучены связи, написаны и исполнены запросы, SELECT сгенерирован через меню таблицы. [Ход работы и результаты](manual_sql_practice.md). Настольный DBeaver не использовался.

Жизненный цикл фильма: отсутствие → POST API → SELECT и сравнение полей → DELETE API → отсутствие. Стабильное удаление готовит фильм через ORM и использует сгенерированный id. Никаких фиксированных чужих ID. Учебные счета Stan/Bob имеют уникальные суффиксы; успех 1000/500 → 800/700, недостаток средств и ошибка после flush → 1000/500. Оба счёта блокируются в одинаковом порядке; итог читается новой сессией. Cleanup удаляет только записи конкретного теста.

## Mock, Stub, Fake, WireMock

TodayIsHoliday проверяет формат и существование даты; часы валидируются WorldClockResponse с alias $id. Mock задаёт 1 января и проверяет единственный вызов; Stub возвращает 9 мая; Fake обслуживает настоящий HTTP с фиксированным 13 февраля. Сбой зависимости предотвращает запрос к сервису праздников. WireMock возвращает погоду 25 градусов и часы 8 марта; mappings уникальны и удаляются по своим ID, чужой сервер не сбрасывается.

Даты фиксированы, поэтому тесты не зависят от сегодняшнего дня/полуночи. FILETIME вычисляется от 1601 года, а не от Unix epoch. Внешний worldclockapi.com не является обязательной зависимостью тестов.

## Allure и soft assertions

Все Movies-сценарии имеют epic/feature/story/title/description/severity/owner и pytest-марки; request/response JSON приложены к HTTP-шагам. Пароли, Authorization и токены рекурсивно заменяются на <redacted>; заголовки и полные URL с email не вкладываются. --allure-no-capture отключает автоматические stdout/log-вложения.

Пример soft assertions вызывает настоящий AuthApi с мокированным HTTP и проверяет RegisterUserResponse. Каждый soft check независим: ошибка имени не препятствует проверкам email и ролей. В отдельном отчёте practice/test_soft_assertions.py видны последующие успешные шаги и вложение reached-after-failure. Этот тест намеренно красный и не входит в testpaths=tests. Retry-пример также изолирован: первая попытка падает, вторая проходит; обычные API/DB тесты не ретраятся автоматически.

```sh
python -m pytest -q --alluredir=allure-results
allure generate allure-results --clean -o allure-report
allure open allure-report
python -m pytest -q practice/test_soft_assertions.py --alluredir=reports/soft-results  # ожидается exit 1
allure generate reports/soft-results --clean -o reports/soft-report
```

Для воспроизведения команд и ожидаемых негативных исходов: `python -m practice.run_checks`. Сетевые группы запускаются последовательно: одновременно с этим сценарием другой полный прогон запускать не следует.
