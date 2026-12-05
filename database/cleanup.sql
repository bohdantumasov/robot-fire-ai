DELETE FROM public.telemetry WHERE NOT important AND created_unix < extract(epoch from now())-86400;
