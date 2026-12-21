\set ON_ERROR_STOP on
\getenv owner_password DB_OWNER_PASSWORD
\getenv api_password DB_API_PASSWORD
SELECT 'CREATE ROLE litrava_owner LOGIN' WHERE NOT EXISTS
    (SELECT FROM pg_roles WHERE rolname = 'litrava_owner') \gexec
SELECT 'CREATE ROLE litrava_api LOGIN' WHERE NOT EXISTS
    (SELECT FROM pg_roles WHERE rolname = 'litrava_api') \gexec
ALTER ROLE litrava_owner WITH PASSWORD :'owner_password';
ALTER ROLE litrava_api WITH PASSWORD :'api_password';
SELECT 'CREATE DATABASE litrava_test' WHERE NOT EXISTS
    (SELECT FROM pg_database WHERE datname = 'litrava_test') \gexec
REVOKE ALL ON DATABASE litrava_demo, litrava_test FROM PUBLIC;
GRANT CONNECT ON DATABASE litrava_demo, litrava_test TO litrava_owner, litrava_api;
\connect litrava_demo
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO litrava_owner;
GRANT USAGE ON SCHEMA public TO litrava_api;
\connect litrava_test
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS pgcrypto;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE, CREATE ON SCHEMA public TO litrava_owner;
GRANT USAGE ON SCHEMA public TO litrava_api;
COMMENT ON DATABASE litrava_test IS 'Litrava M0 isolated test database';
