-- Run this as the postgres superuser:
-- sudo -u postgres psql -f setup_db.sql

-- Create the app user
DO $$
BEGIN
   IF NOT EXISTS (
      SELECT FROM pg_catalog.pg_roles WHERE rolname = 'job_recommender_user'
   ) THEN
      CREATE USER job_recommender_user WITH PASSWORD 'yourAppPassword123';
   END IF;
END
$$;

-- Create the database
SELECT 'CREATE DATABASE job_recommender OWNER job_recommender_user'
WHERE NOT EXISTS (
   SELECT FROM pg_database WHERE datname = 'job_recommender'
)\gexec

-- Grant privileges
GRANT ALL PRIVILEGES ON DATABASE job_recommender TO job_recommender_user;

\echo 'Database setup complete.'
