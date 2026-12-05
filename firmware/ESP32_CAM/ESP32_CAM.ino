#include <WiFi.h>
#include <esp_now.h>
#include <esp_wifi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_ADS1X15.h>
#include <TinyGPSPlus.h>
#include "config.h"
#include "protocol.h"
// Arduino ESP32 core 3.x. Network callbacks copy data into a bounded FreeRTOS queue.
WiFiClient wifi;PubSubClient mqtt(wifi);Adafruit_BME280 bme;Adafruit_ADS1115 adc;TinyGPSPlus gps;
QueueHandle_t rx;bool bmeOk=false,adcOk=false,fireMode=false,localAlert=false;
uint64_t node;uint32_t boot,seq=0,lastRead=0,lastSend=0,lastBeat=0,lastConnect=0,lastAlert=0;
Packet latest{};
const uint8_t broadcast[]={255,255,255,255,255,255};
struct Frame { uint8_t len; uint8_t bytes[sizeof(Packet)]; };
struct Pending { Packet p;uint32_t last;uint8_t tries;bool used; } pending[MAX_PENDING]{};
struct Seen {String id;uint32_t at;} seen[96];unsigned seenIndex=0;
bool recently(const String &id,uint32_t duration){for(auto &v:seen)if(v.id==id && millis()-v.at<duration)return true;seen[seenIndex]={id,millis()};seenIndex=(seenIndex+1)%96;return false;}
void receive(const esp_now_recv_info_t*,const uint8_t *data,int len){if(len!=sizeof(Packet)&&len!=sizeof(Control))return;Frame f{};f.len=len;memcpy(f.bytes,data,len);xQueueSend(rx,&f,0);}
void sendControl(Control c){signControl(c);esp_now_send(broadcast,(uint8_t*)&c,sizeof(c));}
void handleControl(Control c,bool fromMqtt){if(!validControl(c))return;String id=c.id;
 if(c.kind==1){for(auto &v:pending)if(v.used && packetId(v.p)==id)v.used=false;}
 else {char my[17];snprintf(my,sizeof(my),"%016llx",(unsigned long long)node);if(id==my)fireMode=c.kind==2;}
 String tag=String(c.kind)+":"+id;
 if(!recently(tag,800)&&c.hops<MAX_HOPS){if(!fromMqtt)c.hops++;sendControl(c);}
}
void mqttReceive(char *topic,uint8_t *data,unsigned len){if(len>=35)return;Control c{};String t=topic;
 if(t=="fire/ack"){memcpy(c.id,data,len);c.kind=1;}
 else if(t.startsWith("fire/mode/") && len==1){String id=t.substring(10);if(id.length()!=16)return;id.toCharArray(c.id,sizeof(c.id));c.kind=data[0]=='1'?2:3;}
 else return;signControl(c);handleControl(c,true);
}
void enqueue(Packet p){
 String id=packetId(p);for(auto &v:pending)if(v.used&&packetId(v.p)==id)return;
 for(auto &v:pending)if(!v.used){v={p,0,0,true};return;}
 // Bound memory; evict a non-alarm packet first. No flash persistence in this prototype.
 for(auto &v:pending)if(!(v.p.flags&4)){v={p,0,0,true};return;}
 Serial.println("Buffer full: packet dropped");
}
void receiveFrames(){Frame f;while(xQueueReceive(rx,&f,0)==pdTRUE){
 if(f.len==sizeof(Control)){Control c;memcpy(&c,f.bytes,sizeof(c));handleControl(c,false);continue;}
 Packet p;memcpy(&p,f.bytes,sizeof(p));if(!validPacket(p)||p.node==node||p.hops>=MAX_HOPS)continue;
 if(recently(packetId(p),1500))continue;p.hops++;enqueue(p);
 }}
void sendPending(){for(auto &v:pending){if(!v.used)continue;uint32_t age=millis()-v.last;if(v.last&&age<(v.tries<3?2000:15000))continue;
 if(!v.last || v.tries<3)v.tries++;v.last=millis();
 if(mqtt.connected())mqtt.publish("fire/packet",(uint8_t*)&v.p,sizeof(Packet),false);
 else if(v.p.hops<MAX_HOPS)esp_now_send(broadcast,(uint8_t*)&v.p,sizeof(Packet));
 // Keep until end-to-end application ACK; retries slow down after the first three.
 }}
void readSensors(){latest.flags=0;latest.temp=latest.humidity=latest.pressure=latest.gas=0;
 if(bmeOk&&adcOk){float t=bme.readTemperature(),h=bme.readHumidity(),p=bme.readPressure()/100.0f;int16_t g=adc.readADC_SingleEnded(0);
 if(isfinite(t)&&isfinite(h)&&isfinite(p)&&g>=0){latest.temp=t;latest.humidity=h;latest.pressure=p;latest.gas=g;latest.flags|=1;}}
 if(ENABLE_GPS){while(Serial1.available())gps.encode(Serial1.read());if(gps.location.isValid()&&gps.location.age()<10000){latest.lat=gps.location.lat();latest.lon=gps.location.lng();latest.flags|=2;}}
 localAlert=(latest.flags&1)&&(latest.temp>=DEMO_TEMP||latest.gas>=DEMO_GAS);if(localAlert)latest.flags|=4;
}
void produce(uint8_t kind){Packet p=latest;p.node=node;p.boot=boot;p.seq=++seq;p.kind=kind;p.uptime=millis()/1000.0f;p.hops=0;signPacket(p);enqueue(p);}
void setup(){Serial.begin(115200);node=ESP.getEfuseMac();boot=esp_random();Wire.begin(SDA_PIN,SCL_PIN);bmeOk=bme.begin(0x76,&Wire);if(!bmeOk)bmeOk=bme.begin(0x77,&Wire);adcOk=adc.begin(0x48,&Wire);if(ENABLE_GPS)Serial1.begin(9600,SERIAL_8N1,GPS_RX,GPS_TX);
 WiFi.mode(WIFI_STA);WiFi.setAutoReconnect(false);esp_wifi_set_channel(WIFI_CHANNEL,WIFI_SECOND_CHAN_NONE);rx=xQueueCreate(24,sizeof(Frame));if(!rx||esp_now_init()!=ESP_OK){Serial.println("ESP-NOW initialization failed");while(true)delay(1000);}
 esp_now_peer_info_t peer{};memcpy(peer.peer_addr,broadcast,6);peer.channel=WIFI_CHANNEL;peer.ifidx=WIFI_IF_STA;esp_now_add_peer(&peer);esp_now_register_recv_cb(receive);
 WiFi.begin(WIFI_SSID,WIFI_PASSWORD,WIFI_CHANNEL);mqtt.setServer(MQTT_HOST,1883);mqtt.setCallback(mqttReceive);mqtt.setSocketTimeout(1);mqtt.setBufferSize(256);readSensors();produce(1);produce(2);
}
void loop(){uint32_t now=millis();receiveFrames();
 if(now-lastConnect>=10000){lastConnect=now;if(WiFi.status()!=WL_CONNECTED){WiFi.disconnect(false,false);esp_wifi_set_channel(WIFI_CHANNEL,WIFI_SECOND_CHAN_NONE);WiFi.begin(WIFI_SSID,WIFI_PASSWORD,WIFI_CHANNEL);}else if(!mqtt.connected()){char id[24];snprintf(id,sizeof(id),"sector-%llx",(unsigned long long)node);if(mqtt.connect(id,MQTT_USER,MQTT_PASSWORD)){mqtt.subscribe("fire/ack",1);mqtt.subscribe("fire/mode/#",1);}}}
 if(WiFi.status()==WL_CONNECTED)mqtt.loop();
 if(now-lastRead>=SENSOR_MS){lastRead=now;readSensors();if(localAlert&&(!lastAlert||now-lastAlert>=FIRE_MS)){lastAlert=now;produce(1);lastSend=now;}}
 if(now-lastSend>=(fireMode||localAlert?FIRE_MS:NORMAL_MS)){lastSend=now;produce(1);}
 if(now-lastBeat>=HEARTBEAT_MS){lastBeat=now;produce(2);}sendPending();delay(10);
}
