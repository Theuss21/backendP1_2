from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import datetime
import config

_client = None

def db():
    global _client
    if _client is None:
        if not config.MONGO_URL:
            raise RuntimeError('MONGO_URL não configurado')
        _client = AsyncIOMotorClient(config.MONGO_URL)
    return _client[config.MONGO_DB]

async def insert_message(doc: dict) -> str:
    doc.setdefault('created_at', datetime.datetime.utcnow())
    res = await db()['messages'].insert_one(doc)
    return str(res.inserted_id)

async def get_messages(room: str, limit: int = 20, before_id: str | None = None):
    query = {'room': room}
    if before_id:
        try:
            oid = ObjectId(before_id)
        except Exception:
            raise ValueError('before_id inválido')
        query['_id'] = {'$lt': oid}
    cursor = db()['messages'].find(query).sort('_id', -1).limit(limit)
    docs = []
    async for d in cursor:
        docs.append(d)
    return docs
