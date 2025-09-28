from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from routes.messages import router as messages_router
from ws_manager import WSManager
from models import MessageIn, serialize
import database, config, json
from pathlib import Path

app = FastAPI(title='trabalhoP1_2 - versão limpa')
app.include_router(messages_router)

ROOT = Path(__file__).parent
app.mount('/static', StaticFiles(directory=str(ROOT / 'static')), name='static')

@app.get('/', include_in_schema=False)
async def index():
    return FileResponse(str(ROOT / 'static' / 'index.html'))

ws_manager = WSManager()

@app.websocket('/ws/{room}')
async def websocket_endpoint(websocket: WebSocket, room: str):
    await ws_manager.connect(room, websocket)
    try:
        cursor = await database.get_messages(room=room, limit=20, before_id=None)
        cursor.reverse()
        items = [serialize(d) for d in cursor]
        await websocket.send_json({'type': 'history', 'items': items})

        while True:
            data = await websocket.receive_text()
            try:
                payload = json.loads(data)
            except Exception:
                await websocket.send_json({'error': 'payload inválido'})
                continue

            try:
                msg = MessageIn(**payload)
            except Exception as e:
                await websocket.send_json({'error': 'validação falhou', 'detail': str(e)})
                continue

            doc = {'room': room, 'username': msg.username[:100], 'content': msg.content[:2000]}
            inserted = await database.insert_message(doc)
            doc['_id'] = inserted
            out = serialize(doc)
            await ws_manager.broadcast(room, {'type': 'message', 'item': out})
    except WebSocketDisconnect:
        await ws_manager.disconnect(room, websocket)
