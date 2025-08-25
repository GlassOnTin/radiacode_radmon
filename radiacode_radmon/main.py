#!/usr/bin/env python3
"""RadiaCode to Radmon.org and Home Assistant bridge"""
import argparse
import asyncio
import time
import logging
import os
from datetime import datetime
from typing import Optional
from radiacode import RadiaCode
from radiacode.types import RealTimeData
import aiohttp
from radiacode_radmon.mqtt_homeassistant import MQTTHomeAssistant

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if os.environ.get('DEBUG') else logging.INFO,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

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
                    logger.info(f"Uploaded {cpm} CPM to Radmon - Response: {response_text.strip()}")
                    return True
                else:
                    logger.error(f"Failed upload to Radmon. Status: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error uploading to Radmon: {e}")
            return False

async def main():
    parser = argparse.ArgumentParser(description='RadiaCode to Radmon.org and Home Assistant bridge')
    parser.add_argument('--radmon-user', required=True, help='Radmon.org username')
    parser.add_argument('--radmon-password', required=True, help='Radmon.org data sending password')
    parser.add_argument('--bluetooth-mac', default=None, help='Bluetooth MAC address of RadiaCode device')
    parser.add_argument('--listen-host', default='0.0.0.0', help='Web server host (not implemented)')
    parser.add_argument('--listen-port', default=8102, type=int, help='Web server port (not implemented)')
    
    # MQTT/Home Assistant arguments
    parser.add_argument('--mqtt-broker', default=None, help='MQTT broker hostname/IP for Home Assistant')
    parser.add_argument('--mqtt-port', default=1883, type=int, help='MQTT broker port')
    parser.add_argument('--mqtt-username', default=None, help='MQTT username')
    parser.add_argument('--mqtt-password', default=None, help='MQTT password')
    parser.add_argument('--mqtt-device-name', default='RadiaCode', help='Device name for Home Assistant')
    
    args = parser.parse_args()
    
    # Override from environment variables if present
    args.mqtt_broker = os.environ.get('MQTT_BROKER', args.mqtt_broker)
    args.mqtt_port = int(os.environ.get('MQTT_PORT', args.mqtt_port))
    args.mqtt_username = os.environ.get('MQTT_USERNAME', args.mqtt_username)
    args.mqtt_password = os.environ.get('MQTT_PASSWORD', args.mqtt_password)
    args.mqtt_device_name = os.environ.get('MQTT_DEVICE_NAME', args.mqtt_device_name)
    
    logger.info(f"Starting RadiaCode bridge for Radmon user: {args.radmon_user}")
    
    # Initialize MQTT if configured
    mqtt_client: Optional[MQTTHomeAssistant] = None
    if args.mqtt_broker:
        logger.info(f"Initializing MQTT connection to {args.mqtt_broker}:{args.mqtt_port}")
        mqtt_client = MQTTHomeAssistant(
            broker=args.mqtt_broker,
            port=args.mqtt_port,
            username=args.mqtt_username,
            password=args.mqtt_password,
            device_name=args.mqtt_device_name
        )
        if await mqtt_client.connect():
            logger.info("MQTT Home Assistant integration enabled")
        else:
            logger.warning("Failed to connect to MQTT broker, continuing without Home Assistant integration")
            mqtt_client = None
    
    # Connect to RadiaCode
    logger.info("Connecting to RadiaCode...")
    try:
        if args.bluetooth_mac:
            rc = RadiaCode(bluetooth_mac=args.bluetooth_mac)
        else:
            rc = RadiaCode()
        logger.info("Connected to RadiaCode")
    except Exception as e:
        logger.error(f"Failed to connect to RadiaCode: {e}")
        if mqtt_client:
            await mqtt_client.disconnect()
        return
    
    # Main loop
    last_radmon_upload = 0
    last_mqtt_publish = 0
    mqtt_publish_interval = 10  # Publish to MQTT every 10 seconds
    
    try:
        while True:
            try:
                # Get latest data
                databuf = rc.data_buf()
                
                # Find most recent RealTimeData
                latest_data = None
                for v in databuf:
                    if isinstance(v, RealTimeData):
                        latest_data = v
                
                if latest_data:
                    current_time = time.time()
                    cpm = int(latest_data.count_rate * 60)
                    
                    # Upload to Radmon every 60 seconds
                    if (current_time - last_radmon_upload) >= 60:
                        await upload_to_radmon(args.radmon_user, args.radmon_password, cpm, latest_data.dt)
                        last_radmon_upload = current_time
                    
                    # Publish to MQTT/Home Assistant
                    if mqtt_client and (current_time - last_mqtt_publish) >= mqtt_publish_interval:
                        mqtt_data = {
                            'cpm': cpm,
                            'dose_rate': round(latest_data.dose_rate, 3) if hasattr(latest_data, 'dose_rate') else round(cpm * 0.0065, 3),
                            'count_rate': round(latest_data.count_rate, 2),
                            'total_counts': latest_data.dose_value if hasattr(latest_data, 'dose_value') else 0,
                            'duration': latest_data.duration if hasattr(latest_data, 'duration') else 0,
                            'timestamp': latest_data.dt.isoformat()
                        }
                        await mqtt_client.publish_data(mqtt_data)
                        last_mqtt_publish = current_time
                
                await asyncio.sleep(1)
                
            except KeyboardInterrupt:
                raise
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                await asyncio.sleep(5)
                
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        # Clean shutdown
        if mqtt_client:
            await mqtt_client.disconnect()
        logger.info("Shutdown complete")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass