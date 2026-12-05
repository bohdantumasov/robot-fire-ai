import json
import config
class Cloud:
    def __init__(self):
        self.enabled=bool(config.SUPABASE_URL and config.SUPABASE_KEY)
    def sync(self,store):
        if not self.enabled:return 0
        import requests
        rows=list(store.db.execute('SELECT * FROM sync_queue ORDER BY important DESC,created LIMIT 100'))
        if not rows:return 0
        body=[{'id':r['id'],'created_unix':r['created'],'important':bool(r['important']),'payload':json.loads(r['payload'])} for r in rows]
        url=config.SUPABASE_URL.rstrip('/')+'/rest/v1/telemetry?on_conflict=id'
        res=requests.post(url,json=body,headers={'apikey':config.SUPABASE_KEY,'Authorization':'Bearer '+config.SUPABASE_KEY,'Prefer':'resolution=merge-duplicates,return=minimal'},timeout=10)
        res.raise_for_status()
        with store.db:store.db.executemany('DELETE FROM sync_queue WHERE id=?',[(r['id'],) for r in rows])
        return len(rows)
