-- =============================================================================
-- local-teardown.sql — remove de_notes_test so local-setup.sql can run fresh
--
-- Dialect: PostgreSQL. Run while connected to another database (not de_notes_test):
--   psql -h localhost -U postgres -d postgres -v ON_ERROR_STOP=1 -f local-teardown.sql
--
-- Terminates open sessions on de_notes_test, then drops the database.
-- =============================================================================

SELECT pg_terminate_backend(a.pid)
FROM pg_stat_activity AS a
WHERE a.datname = 'de_notes_test'
  AND a.pid <> pg_backend_pid();

DROP DATABASE IF EXISTS de_notes_test;