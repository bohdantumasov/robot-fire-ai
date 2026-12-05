#include <NimBLEDevice.h>
// Optional external BLE peripheral. STOP-only proof of transport. No motor commands.
#define SERVICE "10f00001-1111-4222-8333-123456789abc"
#define WRITE "10f00002-1111-4222-8333-123456789abc"
class Receiver:public NimBLECharacteristicCallbacks{
 void onWrite(NimBLECharacteristic* c,NimBLEConnInfo&) override{if(c->getValue()=="STOP")Serial2.println("STOP");}
};
class Server:public NimBLEServerCallbacks{
 void onDisconnect(NimBLEServer*,NimBLEConnInfo&,int) override{Serial2.println("STOP");NimBLEDevice::startAdvertising();}
};
void setup(){Serial2.begin(9600,SERIAL_8N1,16,17);NimBLEDevice::init("PRIZM-Bench");auto s=NimBLEDevice::createServer();s->setCallbacks(new Server());auto service=s->createService(SERVICE);auto c=service->createCharacteristic(WRITE,NIMBLE_PROPERTY::WRITE);c->setCallbacks(new Receiver());service->start();NimBLEDevice::getAdvertising()->addServiceUUID(SERVICE);NimBLEDevice::startAdvertising();}
void loop(){delay(100);}
