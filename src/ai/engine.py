import json,uuid
import config
class Engine:
    def __init__(self,store,models): self.store=store;self.models=models
    def process(self,p,now):
        with self.store.db:
            return self._process(p,now)
    def _process(self,p,now):
        s=self.store; node=f'{p.node:016x}'
        if not s.ingest(p,now,commit=False):return False
        if p.kind!=1 or not p.flags&1:return True
        rows=s.history(node,now,config.DETECTION_WINDOW); result=self.models.infer(rows)
        event=s.db.execute("SELECT * FROM fire_events WHERE node=? AND ended IS NULL ORDER BY started DESC LIMIT 1",(node,)).fetchone()
        alarm=result['fire_probability']>=config.FIRE_THRESHOLD or bool(p.flags&4)
        if alarm and event is None:
            eid=str(uuid.uuid4());s.db.execute('INSERT INTO fire_events VALUES(?,?,?,NULL,?)',(eid,node,now,'ACTIVE'))
            s.db.execute('UPDATE sensor_data SET event_id=? WHERE node=? AND ts>=?',(eid,node,now-config.DETECTION_WINDOW))
        else:eid=event['id'] if event else None
        if eid:
            s.db.execute('UPDATE sensor_data SET event_id=? WHERE id=?',(eid,p.id))
            # No automatic declaration of extinguishment; require an operator.
            s.db.execute('INSERT INTO predictions VALUES(?,?,?,?,?)',(p.id,node,now,eid,json.dumps(result)))
        s.enqueue(p.id,now,{'node':node,'data':rows[-1],'analysis':result,'event_id':eid,'alarm':alarm},bool(eid))
        return True
    def active_nodes(self):return {r[0] for r in self.store.db.execute('SELECT node FROM fire_events WHERE ended IS NULL')}
