import struct, hmac, hashlib, math
from dataclasses import dataclass
# Packed little-endian payload. ESP-NOW hop counter is transport metadata.
BODY=struct.Struct('<QIIBBfffffff')
SIZE=BODY.size+16+1
@dataclass(frozen=True)
class Packet:
    node:int; boot:int; seq:int; kind:int; flags:int
    temp:float; humidity:float; pressure:float; gas:float; lat:float; lon:float; uptime:float
    hops:int=0
    @property
    def id(self): return f'{self.node:016x}-{self.boot:08x}-{self.seq:08x}'
    def encode(self,key):
        b=BODY.pack(self.node,self.boot,self.seq,self.kind,self.flags,self.temp,self.humidity,self.pressure,self.gas,self.lat,self.lon,self.uptime)
        return b+hmac.digest(key,b,'sha256')[:16]+bytes([self.hops])
    @classmethod
    def decode(cls,raw,key):
        if len(raw)!=SIZE or not key: raise ValueError('packet length/key')
        b=raw[:BODY.size]
        if not hmac.compare_digest(raw[BODY.size:-1],hmac.digest(key,b,'sha256')[:16]): raise ValueError('signature')
        p=cls(*BODY.unpack(b),raw[-1]); p.validate(); return p
    def validate(self):
        if not self.node or self.kind not in (1,2) or self.hops>5 or self.flags&~7: raise ValueError('metadata')
        if not all(math.isfinite(x) for x in (self.temp,self.humidity,self.pressure,self.gas,self.lat,self.lon,self.uptime)): raise ValueError('nonfinite')
        if self.flags&1 and not (-40<=self.temp<=85 and 0<=self.humidity<=100 and 300<=self.pressure<=1100 and 0<=self.gas<=32767): raise ValueError('sensor range')
        if self.flags&2 and not (-90<=self.lat<=90 and -180<=self.lon<=180): raise ValueError('GPS')
