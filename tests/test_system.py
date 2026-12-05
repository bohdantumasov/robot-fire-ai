import unittest,tempfile,time
from pathlib import Path
import config
from src.network.protocol import Packet,SIZE
from src.database.sqlite_manager import Store
from src.ai.engine import Engine
from src.ai.model_bundle import Models
from src.navigation.dstar_lite import DStarLite
class TestSystem(unittest.TestCase):
    def setUp(self):self.tmp=tempfile.TemporaryDirectory();self.store=Store(Path(self.tmp.name)/'test.db')
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def packet(self,seq=1,flags=1,hops=0,kind=1):return Packet(1,1,seq,kind,flags,25,60,1000,800,0,0,seq*30,hops)
    def test_protocol(self):
        p=self.packet();raw=p.encode(b'key');self.assertEqual(len(raw),SIZE);self.assertEqual(Packet.decode(raw,b'key'),p)
        with self.assertRaises(ValueError):Packet.decode(raw,b'wrong')
    def test_duplicate_and_status(self):
        p=self.packet(hops=1);self.assertTrue(self.store.ingest(p,100));self.assertFalse(self.store.ingest(p,101));self.assertEqual(self.store.statuses(101)[0]['status'],'RELAY');self.assertEqual(self.store.statuses(131)[0]['status'],'OFFLINE')
    def test_history_and_cleanup(self):
        self.store.ingest(self.packet(),100);self.store.ingest(self.packet(2),500);self.assertEqual(len(self.store.history('0000000000000001',500,300)),1);self.store.cleanup(100000);self.assertEqual(self.store.db.execute('SELECT count(*) FROM sensor_data').fetchone()[0],0)
    def test_fire(self):
        e=Engine(self.store,Models(config.MODEL_DIR));e.process(self.packet(flags=5),100);self.assertIn('0000000000000001',e.active_nodes());self.store.cleanup(100000);self.assertEqual(self.store.db.execute('SELECT count(*) FROM sensor_data').fetchone()[0],1)
    def test_bad_sensor(self):self.store.ingest(self.packet(flags=0),100);self.assertEqual(self.store.db.execute('SELECT count(*) FROM sensor_data').fetchone()[0],0)
    def test_dstar(self):
        p=DStarLite(4,4,(0,0),(3,3));old=p.path();self.assertEqual(len(old),7);p.change(old[1]);new=p.path();self.assertNotIn(old[1],new);p.change(new[1]);self.assertEqual(p.path(),[])
if __name__=='__main__':unittest.main()
