#pragma once
#include <Arduino.h>
#include <mbedtls/md.h>
#include <stddef.h>
#include "secrets.h"
struct __attribute__((packed)) Packet {
 uint64_t node; uint32_t boot,seq; uint8_t kind,flags;
 float temp,humidity,pressure,gas,lat,lon,uptime;
 uint8_t mac[16],hops;
};
static_assert(sizeof(Packet)==63,"Wire format mismatch");
inline void signPacket(Packet &p){
 uint8_t hash[32]; const char *key=PACKET_KEY;
 mbedtls_md_hmac(mbedtls_md_info_from_type(MBEDTLS_MD_SHA256),(const uint8_t*)key,strlen(key),(const uint8_t*)&p,offsetof(Packet,mac),hash);
 memcpy(p.mac,hash,16);
}
inline bool validPacket(Packet p){
 uint8_t old[16];memcpy(old,p.mac,16);signPacket(p);uint8_t diff=0;for(int i=0;i<16;i++)diff|=old[i]^p.mac[i];return diff==0 && p.hops<=5 && (p.kind==1||p.kind==2);
}
inline String packetId(const Packet &p){char s[40];snprintf(s,sizeof(s),"%016llx-%08lx-%08lx",(unsigned long long)p.node,(unsigned long)p.boot,(unsigned long)p.seq);return String(s);}
// Control frames are also authenticated. Hops excluded so relays can decrement TTL.
struct __attribute__((packed)) Control { char id[35]; uint8_t kind; uint8_t mac[16]; uint8_t hops; };
inline void signControl(Control &c){uint8_t hash[32];const char* key=PACKET_KEY;mbedtls_md_hmac(mbedtls_md_info_from_type(MBEDTLS_MD_SHA256),(const uint8_t*)key,strlen(key),(const uint8_t*)&c,offsetof(Control,mac),hash);memcpy(c.mac,hash,16);}
inline bool validControl(Control c){uint8_t old[16];memcpy(old,c.mac,16);signControl(c);uint8_t diff=0;for(int i=0;i<16;i++)diff|=old[i]^c.mac[i];return diff==0 && c.hops<=5 && memchr(c.id,0,sizeof(c.id)) && c.kind<=3;}
