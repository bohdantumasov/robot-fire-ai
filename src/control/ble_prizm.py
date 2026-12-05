"""BLE transport for a verified GATT interface. No physical motion in this demo."""
import os,asyncio
async def probe_stop():
    from bleak import BleakClient
    address=os.environ['PRIZM_ADDRESS'];uuid=os.environ['PRIZM_WRITE_UUID']
    async with BleakClient(address,timeout=10) as client:
        # Only use after confirming the controller implements the documented STOP protocol.
        await client.write_gatt_char(uuid,b'STOP',response=True)
if __name__=='__main__':asyncio.run(probe_stop())
