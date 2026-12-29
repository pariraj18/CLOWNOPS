from datetime import datetime, timezone
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_event_by_code, require_host, require_player
from app.core.config import get_settings
from app.core.security import generate_room_code, generate_session_token, hash_token
from app.database.session import get_db
from app.models import Event, GameRound, Player, Team, TeamMember
from app.schemas.event import (
    CreateEventRequest,
    CreateEventResponse,
    EventDetailResponse,
    EventResponse,
    JoinEventRequest,
    PlayerSessionResponse,
    PlayerSummary,
    ReconnectRequest,
    TeamSummary,
)
from app.services.team_allocator import allocate_teams_once
from app.websocket.manager import manager

router = APIRouter(prefix='/api', tags=['events'])


def _build_event_response(db: Session, event: Event) -> EventResponse:
    participant_count = db.query(Player).filter(Player.event_id == event.id).count()
    return EventResponse(
        id=event.id,
        name=event.name,
        host_nickname=event.host_nickname,
        room_code=event.room_code,
        status=event.status,
        teams_allocated=event.teams_allocated,
        team_count=event.team_count,
        participant_count=participant_count,
        created_at=event.created_at,
    )


def build_event_detail(db: Session, event: Event) -> EventDetailResponse:
    teams = db.query(Team).filter(Team.event_id == event.id).order_by(Team.id.asc()).all()
    players = db.query(Player).filter(Player.event_id == event.id).order_by(Player.id.asc()).all()
    memberships = db.query(TeamMember).filter(TeamMember.event_id == event.id).all()

    team_map: Dict[int, Team] = {t.id: t for t in teams}
    player_to_team: Dict[int, Team] = {}
    team_members_names: Dict[int, List[str]] = {t.id: [] for t in teams}
    player_map: Dict[int, Player] = {p.id: p for p in players}

    for tm in memberships:
        if tm.team_id in team_map and tm.player_id in player_map:
            team = team_map[tm.team_id]
            player_to_team[tm.player_id] = team
            team_members_names[team.id].append(player_map[tm.player_id].nickname)

    participant_list = [
        PlayerSummary(
            id=p.id,
            nickname=p.nickname,
            is_connected=p.is_connected,
            team_id=player_to_team[p.id].id if p.id in player_to_team else None,
            team_name=player_to_team[p.id].name if p.id in player_to_team else None,
            team_color=player_to_team[p.id].color_hex if p.id in player_to_team else None,
        )
        for p in players
    ]

    team_list = [
        TeamSummary(
            id=t.id,
            name=t.name,
            color_hex=t.color_hex,
            member_count=len(team_members_names[t.id]),
            members=team_members_names[t.id],
        )
        for t in teams
    ]

    active_round = (
        db.query(GameRound)
        .filter(
            GameRound.event_id == event.id,
            GameRound.status.in_(['active', 'voting', 'revealed']),
        )
        .order_by(GameRound.round_number.desc())
        .first()
    )

    return EventDetailResponse(
        event=_build_event_response(db, event),
        participants=participant_list,
        teams=team_list,
        current_round_id=active_round.id if active_round else None,
    )


def _player_summary(db: Session, player: Player) -> PlayerSummary:
    tm = (
        db.query(TeamMember)
        .filter(TeamMember.event_id == player.event_id, TeamMember.player_id == player.id)
        .first()
    )
    team = db.query(Team).filter(Team.id == tm.team_id).first() if tm else None
    return PlayerSummary(
        id=player.id,
        nickname=player.nickname,
        is_connected=player.is_connected,
        team_id=team.id if team else None,
        team_name=team.name if team else None,
        team_color=team.color_hex if team else None,
    )


@router.post('/events', response_model=CreateEventResponse, status_code=status.HTTP_201_CREATED)
def create_event(payload: CreateEventRequest, db: Session = Depends(get_db)):
    host_token = generate_session_token()
    room_code = None
    for _ in range(15):
        candidate = generate_room_code()
        exists = db.query(Event).filter(Event.room_code == candidate).first()
        if not exists:
            room_code = candidate
            break
    if not room_code:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail='Unable to allocate a unique room code. Please try again.',
        )

    event = Event(
        name=payload.name,
        host_nickname=payload.host_nickname,
        room_code=room_code,
        host_token_hash=hash_token(host_token),
        status='lobby',
        teams_allocated=False,
        team_count=payload.team_count,
    )
    db.add(event)
    db.commit()
    db.refresh(event)

    return CreateEventResponse(event=_build_event_response(db, event), host_token=host_token)


@router.post('/events/join', response_model=PlayerSessionResponse, status_code=status.HTTP_201_CREATED)
async def join_event(payload: JoinEventRequest, db: Session = Depends(get_db)):
    settings = get_settings()
    event = db.query(Event).filter(Event.room_code == payload.room_code).first()
    if not event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Invalid room code.')
    if event.status == 'finished':
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='This event has ended.')
    if event.teams_allocated and not settings.ALLOW_LATE_JOIN_AFTER_ALLOCATION:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Teams are already locked for this event. New joins are closed.',
        )

    current_count = db.query(Player).filter(Player.event_id == event.id).count()
    if current_count >= settings.MAX_PLAYERS_PER_EVENT:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='This event room has reached maximum capacity.',
        )

    existing = (
        db.query(Player)
        .filter(Player.event_id == event.id, Player.nickname == payload.nickname)
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='That nickname is already taken in this room. Pick another one!',
        )

    session_token = generate_session_token()
    player = Player(
        event_id=event.id,
        nickname=payload.nickname,
        session_token=session_token,
        is_connected=True,
        last_seen_at=datetime.now(timezone.utc),
    )
    db.add(player)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='That nickname is already taken in this room.',
        )
    db.refresh(player)

    detail = build_event_detail(db, event)
    await manager.broadcast_room(
        event.room_code,
        {'type': 'lobby_updated', 'detail': detail.model_dump(mode='json')},
    )

    return PlayerSessionResponse(
        player=_player_summary(db, player),
        event=detail.event,
        session_token=session_token,
    )


@router.post('/sessions/reconnect', response_model=PlayerSessionResponse)
async def reconnect_player(payload: ReconnectRequest, db: Session = Depends(get_db)):
    player = db.query(Player).filter(Player.session_token == payload.session_token).first()
    if not player:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail='Session token not found. Please join with a room code.',
        )
    player.is_connected = True
    player.last_seen_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(player)

    event = db.query(Event).filter(Event.id == player.event_id).first()
    detail = build_event_detail(db, event)
    await manager.broadcast_room(
        event.room_code,
        {'type': 'lobby_updated', 'detail': detail.model_dump(mode='json')},
    )

    return PlayerSessionResponse(
        player=_player_summary(db, player),
        event=detail.event,
        session_token=player.session_token,
    )


@router.get('/sessions/me', response_model=PlayerSessionResponse)
def get_my_session(
    player: Player = Depends(require_player), db: Session = Depends(get_db)
):
    event = db.query(Event).filter(Event.id == player.event_id).first()
    return PlayerSessionResponse(
        player=_player_summary(db, player),
        event=_build_event_response(db, event),
        session_token=player.session_token,
    )


@router.get('/events/{room_code}', response_model=EventDetailResponse)
def get_event_details(
    event: Event = Depends(get_event_by_code), db: Session = Depends(get_db)
):
    return build_event_detail(db, event)


@router.get('/events/{room_code}/participants', response_model=List[PlayerSummary])
def get_participants(
    event: Event = Depends(get_event_by_code), db: Session = Depends(get_db)
):
    return build_event_detail(db, event).participants


@router.post('/events/{room_code}/start', response_model=EventDetailResponse)
@router.post('/events/{room_code}/allocate-teams', response_model=EventDetailResponse)
async def start_event_and_allocate_teams(
    event: Event = Depends(require_host), db: Session = Depends(get_db)
):
    allocate_teams_once(db, event)
    detail = build_event_detail(db, event)

    await manager.broadcast_room(
        event.room_code,
        {'type': 'teams_allocated', 'detail': detail.model_dump(mode='json')},
    )
    return detail


@router.post('/events/{room_code}/finish', response_model=EventDetailResponse)
async def finish_event(
    event: Event = Depends(require_host), db: Session = Depends(get_db)
):
    event.status = 'finished'
    db.commit()
    db.refresh(event)
    detail = build_event_detail(db, event)
    await manager.broadcast_room(
        event.room_code,
        {'type': 'event_finished', 'detail': detail.model_dump(mode='json')},
    )
    return detail
