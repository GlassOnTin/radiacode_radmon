#!/usr/bin/env python3
"""Simple version that focuses on uploading to Radmon"""
import argparse
import asyncio
import time
from datetime import datetime
from radiacode import RadiaCode
from radiacode.types import RealTimeData
import aiohttp

async def upload_to_radmon(user, password, cpm, dt):
    """Upload a single reading to Radmon.org"""
    dtime = dt.strftime("%Y-%m-%d %H:%M:%S")
    params = {
        'user': user,
        'password': password,
        'function': 'submit',
        'datetime': dtime,
        'value': str(cpm),
        'unit': 'CPM'
    }
    
    async with aiohttp.ClientSession() as session:
        try:
            url = "http://www.radmon.org/radmon.php"
            async with session.get(url, params=params) as response:
                response_text = await response.text()
                if response.status == 200:
                    print(f"[{datetime.now()}] Uploaded {cpm} CPM to Radmon - Response: {response_text.strip()}", flush=True)
                    return True
                else:
                    print(f"[{datetime.now()}] Failed upload. Status: {response.status}", flush=True)
                    return False
        except Exception as e:
            print(f"[{datetime.now()}] Error uploading: {e}", flush=True)
            return False

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--radmon-user', required=True)
    parser.add_argument('--radmon-password', required=True)
    parser.add_argument('--bluetooth-mac', default=None)
    parser.add_argument('--listen-host', default='0.0.0.0')  # Ignored in simple version
    parser.add_argument('--listen-port', default=8102)  # Ignored in simple version
    args = parser.parse_args()
    
    print(f"[{datetime.now()}] Starting RadiaCode Radmon uploader for user: {args.radmon_user}", flush=True)
    
    # Connect to RadiaCode
    print(f"[{datetime.now()}] Connecting to RadiaCode...", flush=True)
    if args.bluetooth_mac:
        rc = RadiaCode(bluetooth_mac=args.bluetooth_mac)
    else:
        rc = RadiaCode()
    print(f"[{datetime.now()}] Connected to RadiaCode", flush=True)
    
    # Main loop
    last_upload = 0
    while True:
        try:
            # Get latest data
            databuf = rc.data_buf()
            
            # Find most recent RealTimeData
            latest_data = None
            for v in databuf:
                if isinstance(v, RealTimeData):
                    latest_data = v
            
            # Upload every 60 seconds
            current_time = time.time()
            if latest_data and (current_time - last_upload) >= 60:
                cpm = int(latest_data.count_rate * 60)
                await upload_to_radmon(args.radmon_user, args.radmon_password, cpm, latest_data.dt)
                last_upload = current_time
            
            await asyncio.sleep(1)
            
        except Exception as e:
            print(f"[{datetime.now()}] Error in main loop: {e}", flush=True)
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())