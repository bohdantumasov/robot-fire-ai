import queue,time,logging
import config
from .protocol import Packet
class MQTT:
    def __init__(self):
        import paho.mqtt.client as mqtt
        if len(config.PACKET_KEY)<24 or not config.MQTT_PASSWORD:raise ValueError('Configure credentials first')
        self.queue=queue.Queue(512);self.client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,client_id='firepi')
        self.client.username_pw_set(config.MQTT_USERNAME,config.MQTT_PASSWORD)
        self.client.on_connect=lambda c,u,f,rc,props:c.subscribe('fire/packet',qos=1) if rc==0 else None
        self.client.on_message=self.on_message
    def on_message(self,c,u,msg):
        try:self.queue.put_nowait((Packet.decode(msg.payload,config.PACKET_KEY.encode()),time.time()))
        except (ValueError,queue.Full):logging.warning('Rejected packet or queue full')
    def start(self):self.client.connect_async(config.MQTT_HOST,config.MQTT_PORT);self.client.loop_start()
    def ack(self,p):self.client.publish('fire/ack',p.id,qos=1)
    def mode(self,node,active):self.client.publish('fire/mode/'+node,'1' if active else '0',qos=1,retain=True)
    def stop(self):self.client.disconnect();self.client.loop_stop()
