
#!/usr/bin/env bash

set -Eeuo pipefail

: "${POSTGRES_USER:?POSTGRES_USER is required}"
: "${POSTGRES_DB:?POSTGRES_DB is required}"
: "${AGENT_DB_PASSWORD:?AGENT_DB_PASSWORD is required}"

psql \
    --username "$POSTGRES_USER" \
    --dbname "$POSTGRES_DB" \
    --set=ON_ERROR_STOP=1 <<'SQL'

-- Read the agent password from the container environment.
\getenv agent_db_password AGENT_DB_PASSWORD

-- Create the role if it does not already exist.
SELECT format(
    'CREATE ROLE %I',
    'agent_readonly'
)
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_roles
    WHERE rolname = 'agent_readonly'
)
\gexec

-- Configure the role without administrative privileges.
ALTER ROLE agent_readonly
    WITH LOGIN
    PASSWORD :'agent_db_password'
    NOSUPERUSER
    NOCREATEDB
    NOCREATEROLE
    NOREPLICATION
    NOBYPASSRLS;

-- Allow database connection.
SELECT format(
    'GRANT CONNECT ON DATABASE %I TO %I',
    current_database(),
    'agent_readonly'
)
\gexec

-- Allow access to the public schema.
GRANT USAGE ON SCHEMA public TO agent_readonly;

-- Remove previous table privileges, then grant SELECT only.
REVOKE ALL PRIVILEGES
    ON ALL TABLES IN SCHEMA public
    FROM agent_readonly;

GRANT SELECT
    ON ALL TABLES IN SCHEMA public
    TO agent_readonly;

-- Apply the same read-only permissions to future tables
-- created by the postgres user.
ALTER DEFAULT PRIVILEGES
    FOR ROLE postgres
    IN SCHEMA public
    REVOKE ALL ON TABLES FROM agent_readonly;

ALTER DEFAULT PRIVILEGES
    FOR ROLE postgres
    IN SCHEMA public
    GRANT SELECT ON TABLES TO agent_readonly;

SQL

echo "Read-only agent role configured successfully."
