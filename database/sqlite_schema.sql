PRAGMA journal_mode=WAL;
CREATE TABLE IF NOT EXISTS nodes(node TEXT PRIMARY KEY,last_seen REAL NOT NULL,hops INTEGER NOT NULL,flags INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS packets(id TEXT PRIMARY KEY, node TEXT, received REAL, boot INTEGER, seq INTEGER);
CREATE TABLE IF NOT EXISTS sensor_data(id TEXT PRIMARY KEY,node TEXT,ts REAL,temp REAL,humidity REAL,pressure REAL,gas REAL,lat REAL,lon REAL,uptime REAL,boot INTEGER,seq INTEGER,event_id TEXT);
CREATE INDEX IF NOT EXISTS sensor_time ON sensor_data(node,ts);
CREATE TABLE IF NOT EXISTS fire_events(id TEXT PRIMARY KEY,node TEXT,started REAL,ended REAL,state TEXT);
CREATE TABLE IF NOT EXISTS predictions(id TEXT PRIMARY KEY,node TEXT,ts REAL,event_id TEXT,payload TEXT);
CREATE TABLE IF NOT EXISTS sync_queue(id TEXT PRIMARY KEY,created REAL,important INTEGER,payload TEXT);
