import argparse,time,logging,threading
import config
from src.database.sqlite_manager import Store
from src.database.sync_manager import Cloud
from src.ai.model_bundle import Models
from src.ai.engine import Engine

def live():
    from src.network.mqtt_client import MQTT
    import queue
    store=Store(config.SQLITE_PATH);models=Models(config.MODEL_DIR);engine=Engine(store,models);mqtt=MQTT();mqtt.start();stop=threading.Event()
    def sync_worker():
        local=Store(config.SQLITE_PATH);cloud=Cloud()
        try:
            while not stop.wait(config.CLOUD_SYNC_INTERVAL):
                try:cloud.sync(local)
                except Exception:logging.exception('Cloud unavailable; retained queue')
        finally:local.close()
    t=threading.Thread(target=sync_worker,daemon=True);t.start();last_check=last_cleanup=0
    try:
        while True:
            try:
                p,ts=mqtt.queue.get(timeout=0.5);engine.process(p,ts);mqtt.ack(p);mqtt.mode(f'{p.node:016x}',f'{p.node:016x}' in engine.active_nodes())
            except queue.Empty:pass
            now=time.time()
            if now-last_check>=config.NODE_CHECK_INTERVAL:
                logging.info('Nodes %s',store.statuses(now));last_check=now
            if now-last_cleanup>=config.CLEANUP_INTERVAL:store.cleanup(now);last_cleanup=now
    except KeyboardInterrupt:pass
    finally:stop.set();t.join(timeout=12);mqtt.stop();store.close()
if __name__=='__main__':
    logging.basicConfig(level=logging.INFO);p=argparse.ArgumentParser();p.add_argument('--live-monitor',action='store_true');a=p.parse_args()
    if a.live_monitor:live()
    else:
        from simulations.system_simulation import run
        run()
