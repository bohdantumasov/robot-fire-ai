import tempfile,time,json
from pathlib import Path
import config
from src.network.protocol import Packet
from src.database.sqlite_manager import Store
from src.ai.engine import Engine
from src.ai.model_bundle import Models
from src.navigation.dstar_lite import DStarLite

def run():
    with tempfile.TemporaryDirectory() as tmp:
        s=Store(Path(tmp)/'simulation.db');e=Engine(s,Models(config.MODEL_DIR));now=time.time();key=b'demo-key'
        for i in range(18):
            hot=i>=10
            for node in (1,2,3):
                if node==3 and i>=12:continue
                alarm=hot and node==2
                p=Packet(node,1,i,1,1|(4 if alarm else 0),65 if alarm else 23,23 if alarm else 65,1000,14500 if alarm else 800,0,0,i*30,1 if node==2 else 0)
                p=Packet.decode(p.encode(key),key);e.process(p,now+i*30)
        planner=DStarLite(8,8,(0,0),(7,7));original=planner.path();planner.change(original[1]);updated=planner.path()
        result={'simulation':True,'nodes':s.statuses(now+17*30),'active_events':sorted(e.active_nodes()),'route_original':original,'route_updated':updated,'prediction_count':s.db.execute('SELECT count(*) FROM predictions').fetchone()[0]}
        print(json.dumps(result,indent=2));s.close();return result
if __name__=='__main__':run()
