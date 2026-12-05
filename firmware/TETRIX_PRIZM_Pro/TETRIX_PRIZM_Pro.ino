// Bench-only STOP protocol for PRIZM Pro. BLE bridge sends ASCII STOP over a verified UART.
// The UART mapping and logic level must be verified against the specific controller.
#include <PRIZM_PRO.h>
PRIZM prizm;
void setup(){prizm.PrizmBegin();prizm.setMotorPowers(0,0);Serial.begin(9600);}
void loop(){while(Serial.available())Serial.read();prizm.setMotorPowers(0,0);delay(20);}
