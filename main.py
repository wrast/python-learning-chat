from dataclasses import dataclass
import datetime
from enum import Enum

from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field
from starlette import status

app = FastAPI()

session_store = []

chat_store = {}


@dataclass
class Session:
    session_id: int
    session_user: str
    created_at: datetime = datetime.datetime.now().replace(microsecond=0)


class Role(str, Enum):
    user = "user"
    assistant = "assistant"


class Message(BaseModel):
    role: Role
    content: str = Field(min_length=1)


class SessionRequest(BaseModel):
    session_user: str = Field(min_length=1)


@app.post('/sessions', status_code=status.HTTP_201_CREATED)
async def create_session(session_request: SessionRequest):
    session_id = len(session_store) + 1
    session_user = session_request.session_user.strip().lower()
    session = Session(session_id, session_user)
    session_store.append(session)
    chat_store[session_id] = []
    return session


@app.post('/sessions/{session_id}/messages', status_code=status.HTTP_204_NO_CONTENT)
async def add_message_to_session(message: Message, session_id: int = Path(gt=0)):
    validate_session(session_id)
    chat_messages: list[Message] = chat_store[session_id]
    chat_messages.append(message)
    chat_store[session_id] = chat_messages


@app.get('/sessions/{session_id}/messages', status_code=status.HTTP_200_OK)
async def get_messages(session_id: int = Path(gt=0), role: Role = None) -> list[Message]:
    validate_session(session_id)
    session_messages: list[Message] = chat_store[session_id]
    if role is not None:
        return [message for message in session_messages if message.role == role]
    return session_messages


def validate_session(session_id):
    found_session = False
    for session in session_store:
        if session.session_id == session_id:
            found_session = True
            break
    if not found_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
