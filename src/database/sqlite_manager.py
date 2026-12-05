import sqlite3,json
from contextlib import nullcontext
from pathlib import Path
import config
class Store:
    def __init__(self,path):
        Path(path).parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(path);self.db.row_factory=sqlite3.Row
        self.db.executescript((config.ROOT/'database/sqlite_schema.sql').read_text())
    def ingest(self,p,now,commit=True):
        node=f'{p.node:016x}'
        with (self.db if commit else nullcontext()):
            c=self.db.execute('INSERT OR IGNORE INTO packets VALUES(?,?,?,?,?)',(p.id,node,now,p.boot,p.seq))
            if not c.rowcount:return False
            newer=self.db.execute('SELECT 1 FROM packets WHERE node=? AND boot=? AND seq>? LIMIT 1',(node,p.boot,p.seq)).fetchone()
            if newer: return False
            self.db.execute('INSERT INTO nodes VALUES(?,?,?,?) ON CONFLICT(node) DO UPDATE SET last_seen=excluded.last_seen,hops=excluded.hops,flags=excluded.flags',(node,now,p.hops,p.flags))
            if p.kind==1 and p.flags&1:
                self.db.execute('INSERT INTO sensor_data VALUES(?,?,?,?,?,?,?,?,?,?,?,?,NULL)',(p.id,node,now,p.temp,p.humidity,p.pressure,p.gas,p.lat if p.flags&2 else None,p.lon if p.flags&2 else None,p.uptime,p.boot,p.seq))
        return True
    def history(self,node,now,seconds):
        return [dict(x) for x in self.db.execute('SELECT * FROM sensor_data WHERE node=? AND ts>=? AND ts<=? ORDER BY ts',(node,now-seconds,now))]
    def statuses(self,now):
        return [dict(x)|{'status': 'OFFLINE' if now-x['last_seen']>config.NODE_TIMEOUT else ('RELAY' if x['hops'] else 'ONLINE')} for x in self.db.execute('SELECT * FROM nodes')]
    def enqueue(self,id,now,payload,important=False):
        self.db.execute('INSERT OR IGNORE INTO sync_queue VALUES(?,?,?,?)',(id,now,int(important),json.dumps(payload,allow_nan=False)))
    def cleanup(self,now):
        cutoff=now-config.DATA_RETENTION_HOURS*3600
        with self.db:
            self.db.execute('DELETE FROM sensor_data WHERE ts<? AND event_id IS NULL',(cutoff,))
            self.db.execute('DELETE FROM packets WHERE received<?',(cutoff,))
            self.db.execute('DELETE FROM sync_queue WHERE created<? AND important=0',(cutoff,))
    def close(self):self.db.close()
