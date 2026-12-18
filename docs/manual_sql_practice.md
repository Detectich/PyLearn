# Ручная SQL-практика урока 658

Выполнена **18 декабря 2026 года через интерфейс CloudBeaver Community 26.3.0**, браузерной SQL-IDE от DBeaver. Использован SQL Editor с реальным подключением к учебной PostgreSQL; настольный DBeaver не использовался. Официальная сборка запущена локально через Java 25 и слушала только 127.0.0.1. Пароли в файлы отчёта не включены.

[Исполненные запросы](manual_sql_practice.sql) · [Результаты из интерфейса](manual_sql_gui_evidence.json)

## Что выполнено в IDE

1. Создано подключение PostgreSQL, выполнен Test connection; затем запрос current_database/current_user/version в SQL Editor. Сервер: PostgreSQL 14.15, база db_movies.
2. Раскрыто дерево Explorer → Databases → db_movies → Schemas → public → Tables. Найдены восемь таблиц: accounts_transaction_template, genres, movies, payments, reviews, tokens, user_mail_confirmations, users.
3. Через information_schema.columns изучены все десять столбцов movies. image_url допускает NULL; location имеет пользовательский enum-тип, created_at — timestamp without time zone, price — integer, rating — double precision.
4. Выполнен запрос к pg_constraint и изучены пять настоящих внешних ключей (таблица ниже).
5. Написан и выполнен LEFT JOIN genres/movies с COUNT, GROUP BY и ORDER BY. Получено 12 жанров; на момент чтения: Драма — 2332, Комедия — 982, Фантастика — 900. Учебная база общая, поэтому числа могут меняться.
6. Выполнен SELECT с WHERE published = true, BETWEEN 100 AND 500, ORDER BY id DESC и LIMIT 5. Получено пять фильмов; видимые цены 421, 237, 155, 377, 350, города MSK/SPB.
7. В дереве таблицы movies открыто контекстное меню **Generate SQL → SELECT**. IDE сгенерировала запрос всех десяти столбцов, включая кавычки вокруг name/location и квалифицированное имя public.movies. Через **Open in SQL Editor** открыт новый редактор, добавлен LIMIT 5 и успешно прочитаны пять строк. Исходный сгенерированный SQL сохранён в SQL-файле.
8. Через **Execute SQL Script** выполнены BEGIN READ ONLY, SHOW transaction_read_only, COUNT и ROLLBACK. Результат SHOW — on, COUNT — 8153. В Statistics: **Executed queries 4 / 4**, Updated Rows: **0**, длительность 712 ms. ROLLBACK завершил явную транзакцию.

## Изученные связи таблиц

| Внешний ключ | Ссылается на |
|---|---|
| movies.genre_id | genres.id |
| payments.movie_id | movies.id |
| reviews.user_id | users.id |
| tokens."userId" | users.id |
| user_mail_confirmations.email | users.email |

У всех пяти ограничений ON UPDATE CASCADE и ON DELETE CASCADE. Например, жанр объединяет много фильмов через movies.genre_id; платежи ссылаются на фильм через payments.movie_id. Эти связи подтверждены pg_get_constraintdef, а не предположены по названиям столбцов. В этой ручной практике изменяющие данные запросы не выполнялись.

В JSON сохранены тексты запросов и прочитанные через GUI результаты. Табличный вид IDE рисует логические значения значками и виртуализирует столбцы; поэтому текст некоторых строк результата содержит только видимую часть. Успех скрипта и режим read-only отдельно подтверждены вкладками Statistics/Result.
