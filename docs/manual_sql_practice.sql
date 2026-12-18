-- Ручная практика в SQL Editor CloudBeaver Community 26.3.0 (DBeaver).
-- Выполнено через интерфейс 18.12.2026 на учебной PostgreSQL.
-- Подключение настраивается отдельно; credentials в этом файле отсутствуют.

-- 1. connection
SELECT current_database() AS database_name, current_user AS database_user, version();

-- 2. tables
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE' ORDER BY table_name;

-- 3. movie_columns
SELECT column_name, data_type, is_nullable FROM information_schema.columns WHERE table_schema = 'public' AND table_name = 'movies' ORDER BY ordinal_position;

-- 4. foreign_keys
SELECT conrelid::regclass::text AS source_table, conname, confrelid::regclass::text AS target_table, pg_get_constraintdef(oid) AS definition FROM pg_constraint WHERE contype = 'f' AND connamespace = 'public'::regnamespace ORDER BY source_table, conname;

-- 5. genres_join_group_by
SELECT g.name AS genre, COUNT(m.id) AS movie_count FROM genres AS g LEFT JOIN movies AS m ON m.genre_id = g.id GROUP BY g.id, g.name ORDER BY movie_count DESC, genre;

-- 6. movies_where_order_limit
SELECT id, name, price, location, published FROM movies WHERE published = true AND price BETWEEN 100 AND 500 ORDER BY id DESC LIMIT 5;

-- 7. generated_select
SELECT id, "name", price, description, image_url, "location", published, rating, genre_id, created_at
FROM public.movies;
-- Для исполнения добавлен LIMIT 5 перед точкой с запятой.

-- 8. read_only_transaction
BEGIN READ ONLY;
SHOW transaction_read_only;
SELECT COUNT(*) AS movies_total FROM movies;
ROLLBACK;

