from pydantic import BaseModel, Field, validator
from datetime import datetime

class MessageIn(BaseModel):
    username: str = Field(..., min_length=1, max_length=100)
    content: str = Field(..., min_length=1, max_length=2000)

    @validator('content')
    def not_blank(cls, v):
        if not v or not v.strip():
            raise ValueError('content não pode ser vazio')
        return v

def serialize(doc: dict) -> dict:
    return {
        'id': str(doc.get('_id')),
        'room': doc.get('room'),
        'username': doc.get('username'),
        'content': doc.get('content'),
        'created_at': doc.get('created_at')
    }
