-- Create per-component databases on first boot.
-- The default `agentmark` DB is the application DB; `langfuse` and `temporal`
-- are auxiliary. Idempotent — safe to re-run.

SELECT 'CREATE DATABASE langfuse OWNER agentmark'
  WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'langfuse')\gexec

SELECT 'CREATE DATABASE temporal OWNER agentmark'
  WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'temporal')\gexec

SELECT 'CREATE DATABASE temporal_visibility OWNER agentmark'
  WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'temporal_visibility')\gexec
