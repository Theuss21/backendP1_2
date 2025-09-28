from fastapi import APIRouter, HTTPException
from models import MessageIn, serialize
import database

router = APIRouter()

@router.get('/rooms/{room}/messages')
async def list_messages(room: str, limit: int = 20, before_id: str | None = None):
    try:
        docs = await database.get_messages(room=room, limit=limit, before_id=before_id)
    except ValueError:
        raise HTTPException(status_code=400, detail='before_id inválido')
    docs.reverse()
    items = [serialize(d) for d in docs]
    next_cursor = items[0]['id'] if items else None
    return {'items': items, 'next_cursor': next_cursor}

@router.post('/rooms/{room}/messages', status_code=201)
async def create_message(room: str, payload: MessageIn):
    doc = {'room': room, 'username': payload.username[:100], 'content': payload.content[:2000]}
    inserted = await database.insert_message(doc)
    doc['_id'] = inserted
    return serialize(doc)
