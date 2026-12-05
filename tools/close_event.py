"""Operator-only research log closure, not proof of extinguishment."""
import argparse,time,sqlite3
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('event_id');p.add_argument('--db',default=str(Path(__file__).resolve().parents[1]/'data/fire_system.db'));a=p.parse_args()
with sqlite3.connect(a.db) as db:
    c=db.execute("UPDATE fire_events SET ended=?,state='OPERATOR_CLOSED' WHERE id=? AND ended IS NULL",(time.time(),a.event_id));print('Updated:',c.rowcount)
