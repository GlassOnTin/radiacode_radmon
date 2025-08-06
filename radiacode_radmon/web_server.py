# web_server.py
from aiohttp import web
import json
import asyncio

async def handle_index(request):
    import os
    html_path = os.path.join(os.path.dirname(__file__), 'index.html')
    return web.FileResponse(html_path)

async def handle_spectrum(request):
    radiacode_manager = request.app['radiacode_manager']
    accum = request.query.get('accum') == 'true'
    spectrum = radiacode_manager.get_spectrum(accum)
    spectrum_data = [(channel, cnt if cnt > 0 else 0.5) for channel, cnt in enumerate(spectrum.counts)]
    
    return web.json_response({
        'coef': [spectrum.a0, spectrum.a1, spectrum.a2],
        'duration': spectrum.duration.total_seconds(),
        'series': [{'name': 'spectrum', 'data': spectrum_data}],
    })

async def handle_spectrum_reset(request):
    radiacode_manager = request.app['radiacode_manager']
    radiacode_manager.reset_spectrum()
    return web.json_response({})

async def websocket_handler(request):
    ws = web.WebSocketResponse()
    await ws.prepare(request)
    
    request.app['websockets'].add(ws)
    try:
        async for _ in ws:
            pass
    finally:
        request.app['websockets'].remove(ws)
    
    return ws

def setup_routes(app):
    app.router.add_get('/', handle_index)
    app.router.add_get('/spectrum', handle_spectrum)
    app.router.add_post('/spectrum/reset', handle_spectrum_reset)

def setup_websocket(app):
    app['websockets'] = set()
    app.router.add_get('/ws', websocket_handler)

    async def broadcast_data(app):
        while True:
            radiacode_manager = app['radiacode_manager']
            history = radiacode_manager.history
            if history:
                data = json.dumps({
                    'series': [
                        {
                            'name': 'countrate',
                            'data': [(int(1000 * x.dt.timestamp()), x.count_rate) for x in history],
                        },
                        {
                            'name': 'doserate',
                            'data': [(int(1000 * x.dt.timestamp()), 10000 * x.dose_rate) for x in history],
                        },
                    ],
                })
                for ws in app['websockets']:
                    await ws.send_str(data)
            await asyncio.sleep(1.0)

    app.on_startup.append(lambda app: asyncio.create_task(broadcast_data(app)))