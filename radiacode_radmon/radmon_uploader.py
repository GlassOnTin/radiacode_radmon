# radmon_uploader.py
import asyncio
import aiohttp
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

class RadmonUploader:
    HOST = "www.radmon.org"
    ENDPOINT = "/radmon.php"

    def __init__(self, config, radiacode_manager):
        self.config = config
        self.radiacode_manager = radiacode_manager

    async def start_uploading(self):
        logger.info(f"Starting Radmon uploader for user: {self.config.radmon_user}")
        while True:
            await self.upload_sample()
            await asyncio.sleep(60)  # Upload every 60 seconds

    async def upload_sample(self):
        logger.info(f"Attempting to upload sample...")
        latest_data = self.radiacode_manager.get_latest_data()
        if not latest_data:
            logger.warning(f"No data available from RadiaCode yet")
            return

        cpm = int(latest_data.count_rate * 60)  # convert count rate to CPM
        # Format datetime as URL-encoded string (space becomes %20)
        dtime = latest_data.dt.strftime("%Y-%m-%d %H:%M:%S")

        params = {
            'user': self.config.radmon_user,
            'password': self.config.radmon_password,
            'function': 'submit',
            'datetime': dtime,
            'value': str(cpm),
            'unit': 'CPM'
        }

        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(f"http://{self.HOST}{self.ENDPOINT}", params=params) as response:
                    response_text = await response.text()
                    if response.status == 200:
                        logger.info(f"Successfully uploaded data to Radmon: {cpm} CPM at {dtime}")
                        logger.info(f"Response: {response_text}")
                        # Also write to file for debugging
                        with open('/tmp/radmon_upload.log', 'a') as f:
                            f.write(f"{dtime}: Uploaded {cpm} CPM - Response: {response_text}\n")
                    else:
                        logger.error(f"Failed to upload data to Radmon. Status: {response.status}")
                        logger.error(f"Response: {response_text}")
            except Exception as e:
                logger.error(f"Error uploading to Radmon: {e}")