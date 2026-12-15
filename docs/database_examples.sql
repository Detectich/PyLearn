-- Только чтение. В DBeaver/psql используйте реквизиты локального .env.
SELECT version();
SELECT table_name FROM information_schema.tables WHERE table_schema = 'public';
SELECT column_name, data_type, is_nullable
FROM information_schema.columns WHERE table_name = 'movies' ORDER BY ordinal_position;
-- JOIN = INNER JOIN: фильмы без совпавшего жанра не попадают в результат.
SELECT m.id, m.name, m.price, g.name AS genre
FROM movies AS m INNER JOIN genres AS g ON g.id = m.genre_id
WHERE m.published = true ORDER BY m.id DESC LIMIT 10;
-- Ограничения без изменения схемы.
SELECT conname, contype, pg_get_constraintdef(oid)
FROM pg_constraint WHERE conrelid = 'movies'::regclass;
-- CRUD с параметрами, commit/rollback и cleanup выполняется в tests/database.
-- Значения привязываются драйвером, не строковой интерполяцией SQL.
