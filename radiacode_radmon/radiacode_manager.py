# radiacode_manager.py
import asyncio
from radiacode import RadiaCode, RealTimeData

class RadiaCodeManager:
    def __init__(self, config):
        self.config = config
        self.rc_conn = RadiaCode(bluetooth_mac=config.bluetooth_mac) if config.bluetooth_mac else RadiaCode()
        self.history = []
        self.max_history_size = 128

    async def process_data(self):
        print(f"Starting RadiaCode data collection...", flush=True)
        while True:
            databuf = self.rc_conn.data_buf()
            data_count = 0
            for v in databuf:
                if isinstance(v, RealTimeData):
                    self.history.append(v)
                    data_count += 1
            
            if data_count > 0:
                print(f"Collected {data_count} data points from RadiaCode", flush=True)
            
            self.history.sort(key=lambda x: x.dt)
            self.history = self.history[-self.max_history_size:]
            
            await asyncio.sleep(1.0)

    def get_latest_data(self):
        return self.history[-1] if self.history else None

    def get_spectrum(self, accum=False):
        return self.rc_conn.spectrum_accum() if accum else self.rc_conn.spectrum()

    def reset_spectrum(self):
        self.rc_conn.spectrum_reset()
