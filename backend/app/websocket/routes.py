from datetime import datetime, timezone

from fastapi import APIRouter, Query, WebSocket, WebSocketDisconnect

from app.api.events import build_event_detail
from app.core.security import verify_token
from app.database.session import SessionLocal
from app.models import Event, Player
from app.websocket.manager import manager

router = APIRouter()


@router.websocket('/ws/{room_code}')
async def room_websocket(
    websocket: WebSocket,
    room_code: str,
    role: str = Query(default='player'),
    token: str = Query(default=''),
):
    player_id: int | None = None
    is_host = role == 'host'
    lobby_payload: dict | None = None

    # Short-lived DB session for handshake only; never hold pool connections open while idle.
    db = SessionLocal()
    try:
        event = db.query(Event).filter(Event.room_code == room_code.strip()).first()
        if not event:
            await websocket.close(code=4404, reason='Room not found')
            return

        if is_host:
            if not verify_token(token, event.host_token_hash):
                await websocket.close(code=4403, reason='Invalid host token')
                return
        else:
            player = (
                db.query(Player)
                .filter(Player.session_token == token, Player.event_id == event.id)
                .first()
            )
            if not player:
                await websocket.close(code=4401, reason='Invalid player session token')
                return
            player_id = player.id
            player.is_connected = True
            player.last_seen_at = datetime.now(timezone.utc)
            db.commit()
            lobby_payload = build_event_detail(db, event).model_dump(mode='json')
    finally:
        db.close()

    if is_host:
        await manager.connect_host(room_code, websocket)
    else:
        await manager.connect_player(room_code, player_id, websocket)
        if lobby_payload is not None:
            await manager.broadcast_room(
                room_code, {'type': 'lobby_updated', 'detail': lobby_payload}
            )

    try:
        await websocket.send_json(
            {
                'type': 'connected',
                'room_code': room_code,
                'role': 'host' if is_host else 'player',
                'connected_players': manager.connected_count(room_code),
            }
        )

        while True:
            raw = await websocket.receive_json()
            if not isinstance(raw, dict):
                await websocket.send_json({'type': 'error', 'detail': 'Invalid message format'})
                continue

            msg_type = raw.get('type')
            if msg_type == 'ping':
                if player_id is not None:
                    ping_db = SessionLocal()
                    try:
                        p = ping_db.query(Player).filter(Player.id == player_id).first()
                        if p:
                            p.last_seen_at = datetime.now(timezone.utc)
                            ping_db.commit()
                    finally:
                        ping_db.close()
                await websocket.send_json({'type': 'pong'})
            else:
                await websocket.send_json(
                    {'type': 'error', 'detail': f'Unsupported client WS message: {msg_type}'}
                )
    except WebSocketDisconnect:
        pass
    finally:
        if is_host:
            await manager.disconnect_host(room_code, websocket)
        elif player_id is not None:
            await manager.disconnect_player(room_code, player_id, websocket)
            disc_db = SessionLocal()
            try:
                event = disc_db.query(Event).filter(Event.room_code == room_code.strip()).first()
                player = disc_db.query(Player).filter(Player.id == player_id).first()
                if player:
                    player.is_connected = False
                    player.last_seen_at = datetime.now(timezone.utc)
                    disc_db.commit()
                if event:
                    detail = build_event_detail(disc_db, event)
                    await manager.broadcast_room(
                        room_code,
                        {'type': 'lobby_updated', 'detail': detail.model_dump(mode='json')},
                    )
            except Exception:
                pass
            finally:
                disc_db.close()
