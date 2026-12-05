CREATE TABLE IF NOT EXISTS public.telemetry(id text PRIMARY KEY,created_unix double precision NOT NULL,important boolean NOT NULL,payload jsonb NOT NULL);
ALTER TABLE public.telemetry ENABLE ROW LEVEL SECURITY;
-- Use a dedicated server credential on the Pi only; never distribute it to browsers.
-- No public policies by default. Add authenticated read-only policies as needed.
-- Schedule cleanup.sql hourly using Supabase Cron, if enabled.
