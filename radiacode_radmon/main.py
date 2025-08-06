# main.py
import argparse
import asyncio
from aiohttp import web
from .config import Config
from .radiacode_manager import RadiaCodeManager
from .radmon_uploader import RadmonUploader
from .web_server import setup_routes, setup_websocket

async def start_background_tasks(app):
    app['radiacode_task'] = asyncio.create_task(app['radiacode_manager'].process_data())
    app['radmon_task'] = asyncio.create_task(app['radmon_uploader'].start_uploading())

async def cleanup_background_tasks(app):
    app['radiacode_task'].cancel()
    app['radmon_task'].cancel()
    try:
        await app['radiacode_task']
    except asyncio.CancelledError:
        pass
    try:
        await app['radmon_task']
    except asyncio.CancelledError:
        pass

async def main_async():
    config = Config.from_args(argparse.ArgumentParser())
    
    app = web.Application()
    app['config'] = config
    app['radiacode_manager'] = RadiaCodeManager(config)
    app['radmon_uploader'] = RadmonUploader(config, app['radiacode_manager'])
    
    setup_routes(app)
    setup_websocket(app)
    
    app.on_startup.append(start_background_tasks)
    app.on_cleanup.append(cleanup_background_tasks)
    
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, config.listen_host, config.listen_port)
    await site.start()
    
    print(f"Server started at http://{config.listen_host}:{config.listen_port}", flush=True)
    print(f"RadiaCode connected, uploading to Radmon as user: {config.radmon_user}", flush=True)
    
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        pass
    finally:
        await runner.cleanup()

def main():
    asyncio.run(main_async())

if __name__ == '__main__':
    main()
