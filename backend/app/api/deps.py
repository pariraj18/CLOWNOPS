from fastapi import Depends, Header, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.security import verify_token
from app.database.session import get_db
from app.models import Event, Player


def get_event_by_code(room_code: str, db: Session = Depends(get_db)) -> Event:
    cleaned = room_code.strip()
    event = db.query(Event).filter(Event.room_code == cleaned).first()
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Event room not found.',
        )
    return event


def require_host(
    event: Event = Depends(get_event_by_code),
    x_host_token: str | None = Header(default=None, alias='X-Host-Token'),
) -> Event:
    if not x_host_token or not verify_token(x_host_token, event.host_token_hash):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='Valid host authorization token required.',
        )
    return event


def require_player(
    x_player_token: str | None = Header(default=None, alias='X-Player-Token'),
    token: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> Player:
    raw = x_player_token or token
    if not raw:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Player session token is required.',
        )
    player = db.query(Player).filter(Player.session_token == raw).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Invalid or expired player session token.',
        )
    return player
