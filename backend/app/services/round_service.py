import asyncio
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database.session import SessionLocal
from app.models import Event, GameRound, Mission, Player, PlayerRole, Submission, TeamMember, Vote
from app.schemas.game import PrivatePlayerRoundState, PublicRoundState, RoundResultResponse
from app.services.game_engine import get_mode_handler
from app.services.scoring_service import build_leaderboard
from app.websocket.manager import manager

# Active round countdown tasks keyed by round_id
_round_timer_tasks: Dict[int, asyncio.Task] = {}


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_aware(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def _remaining_seconds(game_round: GameRound) -> int:
    if game_round.status in ('ended', 'revealed'):
        return 0
    now = _utcnow()
    ends = _ensure_aware(game_round.ends_at)
    return max(0, int((ends - now).total_seconds()))


def serialize_public_round(db: Session, game_round: GameRound) -> PublicRoundState:
    mission = game_round.mission
    options: List[str] = []
    if mission and mission.options_json:
        try:
            options = json.loads(mission.options_json)
        except json.JSONDecodeError:
            options = []

    players = (
        db.query(Player)
        .filter(Player.event_id == game_round.event_id)
        .order_by(Player.id.asc())
        .all()
    )
    handler = get_mode_handler(game_round.mode)
    extras = handler.get_public_extras(db, game_round, players)

    sub_count = db.query(Submission).filter(Submission.round_id == game_round.id).count()
    vote_count = db.query(Vote).filter(Vote.round_id == game_round.id).count()

    return PublicRoundState(
        id=game_round.id,
        event_id=game_round.event_id,
        round_number=game_round.round_number,
        mode=game_round.mode,
        status=game_round.status,
        duration_seconds=game_round.duration_seconds,
        started_at=game_round.started_at,
        ends_at=game_round.ends_at,
        ended_at=game_round.ended_at,
        remaining_seconds=_remaining_seconds(game_round),
        mission_title=mission.title if mission else None,
        prompt_text=mission.prompt_text if mission else None,
        options=options,
        submission_count=sub_count,
        vote_count=vote_count,
        anonymous_submissions=extras.get('anonymous_submissions', []),
        suspects=extras.get('suspects', []),
    )


def get_private_player_state(
    db: Session, game_round: GameRound, player: Player
) -> PrivatePlayerRoundState:
    role = (
        db.query(PlayerRole)
        .filter(PlayerRole.round_id == game_round.id, PlayerRole.player_id == player.id)
        .first()
    )

    my_sub = (
        db.query(Submission)
        .filter(Submission.round_id == game_round.id, Submission.player_id == player.id)
        .first()
    )

    team_has_submitted = False
    if game_round.mode == 'save_the_launch':
        tm = (
            db.query(TeamMember)
            .filter(TeamMember.event_id == game_round.event_id, TeamMember.player_id == player.id)
            .first()
        )
        if tm:
            team_sub = (
                db.query(Submission)
                .filter(
                    Submission.round_id == game_round.id,
                    Submission.submission_scope_key == f'team:{tm.team_id}',
                )
                .first()
            )
            if team_sub:
                team_has_submitted = True
                if my_sub is None:
                    my_sub = team_sub

    has_voted = (
        db.query(Vote)
        .filter(Vote.round_id == game_round.id, Vote.voter_id == player.id)
        .first()
        is not None
    )

    return PrivatePlayerRoundState(
        round_id=game_round.id,
        role_name=role.role_name if role else None,
        private_clue=role.private_clue if role else None,
        is_chaos_agent=role.is_chaos_agent if role else False,
        has_submitted=my_sub is not None,
        team_has_submitted=team_has_submitted,
        has_voted=has_voted,
        my_submission=my_sub.content if my_sub else None,
    )


async def _run_round_timer(round_id: int, room_code: str, duration_seconds: int) -> None:
    try:
        remaining = duration_seconds
        while remaining > 0:
            await asyncio.sleep(1)
            remaining -= 1
            if remaining % 5 == 0 or remaining <= 5:
                await manager.broadcast_room(
                    room_code,
                    {
                        'type': 'round_timer',
                        'round_id': round_id,
                        'remaining_seconds': max(0, remaining),
                    },
                )
        # Timer reached zero: notify room that timer expired (host or auto-logic can close/score)
        db = SessionLocal()
        try:
            game_round = db.query(GameRound).filter(GameRound.id == round_id).first()
            if game_round and game_round.status in ('active', 'voting'):
                await manager.broadcast_room(
                    room_code,
                    {
                        'type': 'round_timer_expired',
                        'round_id': round_id,
                    },
                )
        finally:
            db.close()
    except asyncio.CancelledError:
        return


def cancel_round_timer(round_id: int) -> None:
    task = _round_timer_tasks.pop(round_id, None)
    if task and not task.done():
        task.cancel()


async def start_round(
    db: Session, event: Event, mode: str, duration_seconds: int
) -> GameRound:
    if not event.teams_allocated:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Start the event and allocate teams before launching a game round.',
        )

    active_round = (
        db.query(GameRound)
        .filter(
            GameRound.event_id == event.id,
            GameRound.status.in_(['active', 'voting', 'revealed']),
        )
        .first()
    )
    if active_round:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'Round #{active_round.round_number} is still open. End it before starting a new round.',
        )

    missions = db.query(Mission).filter(Mission.mode == mode).all()
    if not missions:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f'No missions seeded for mode {mode}.',
        )

    used_mission_ids = {
        r.mission_id
        for r in db.query(GameRound.mission_id)
        .filter(GameRound.event_id == event.id, GameRound.mode == mode)
        .all()
        if r.mission_id is not None
    }
    available = [m for m in missions if m.id not in used_mission_ids] or missions
    chosen_mission = secrets.SystemRandom().choice(available)

    last_round = (
        db.query(GameRound)
        .filter(GameRound.event_id == event.id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    next_number = (last_round.round_number + 1) if last_round else 1

    now = _utcnow()
    game_round = GameRound(
        event_id=event.id,
        round_number=next_number,
        mode=mode,
        mission_id=chosen_mission.id,
        status='active',
        duration_seconds=duration_seconds,
        started_at=now,
        ends_at=now + timedelta(seconds=duration_seconds),
    )
    db.add(game_round)
    db.flush()

    players = db.query(Player).filter(Player.event_id == event.id).order_by(Player.id.asc()).all()
    handler = get_mode_handler(mode)
    handler.setup_round(db, game_round, chosen_mission, players)

    db.commit()
    db.refresh(game_round)

    public_state = serialize_public_round(db, game_round)
    await manager.broadcast_room(
        event.room_code,
        {
            'type': 'round_started',
            'round': public_state.model_dump(mode='json'),
        },
    )

    # Send private roles/clues only to each individual player socket
    roles = db.query(PlayerRole).filter(PlayerRole.round_id == game_round.id).all()
    for role in roles:
        await manager.send_to_player(
            event.room_code,
            role.player_id,
            {
                'type': 'private_role',
                'round_id': game_round.id,
                'role_name': role.role_name,
                'private_clue': role.private_clue,
                'is_chaos_agent': role.is_chaos_agent,
            },
        )

    try:
        loop = asyncio.get_running_loop()
        cancel_round_timer(game_round.id)
        _round_timer_tasks[game_round.id] = loop.create_task(
            _run_round_timer(game_round.id, event.room_code, duration_seconds)
        )
    except RuntimeError:
        pass

    return game_round


async def submit_answer(
    db: Session, game_round: GameRound, player: Player, content: str
) -> Submission:
    if game_round.status != 'active':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Submissions are closed for this round.',
        )
    if _utcnow() > _ensure_aware(game_round.ends_at):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Round timer has expired.',
        )
    if game_round.mode == 'who_did_it':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Who Did It uses voting instead of text submissions.',
        )

    team_id: Optional[int] = None
    if game_round.mode == 'save_the_launch':
        tm = (
            db.query(TeamMember)
            .filter(TeamMember.event_id == game_round.event_id, TeamMember.player_id == player.id)
            .first()
        )
        if not tm:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='You must belong to an allocated team to submit a solution.',
            )
        team_id = tm.team_id
        scope_key = f'team:{team_id}'
    else:
        scope_key = f'player:{player.id}'

    submission = Submission(
        round_id=game_round.id,
        player_id=player.id,
        team_id=team_id,
        submission_scope_key=scope_key,
        content=content,
    )
    db.add(submission)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        msg = (
            'Your team has already submitted an answer for this round.'
            if game_round.mode == 'save_the_launch'
            else 'You have already submitted an answer for this round.'
        )
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=msg)

    db.refresh(submission)
    public_state = serialize_public_round(db, game_round)
    await manager.broadcast_room(
        game_round.event.room_code,
        {
            'type': 'round_updated',
            'round': public_state.model_dump(mode='json'),
        },
    )
    return submission


async def submit_vote(
    db: Session,
    game_round: GameRound,
    voter: Player,
    target_player_id: Optional[int],
    target_submission_id: Optional[int],
) -> Vote:
    if game_round.mode == 'who_did_it':
        if game_round.status != 'active':
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='Voting is closed for this round.'
            )
        if target_player_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='target_player_id is required.'
            )
        if target_player_id == voter.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='You cannot vote for yourself.'
            )
        target = (
            db.query(Player)
            .filter(Player.id == target_player_id, Player.event_id == game_round.event_id)
            .first()
        )
        if not target:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Target player not found.')
        vote = Vote(round_id=game_round.id, voter_id=voter.id, target_player_id=target.id)

    elif game_round.mode == 'meme_mayhem':
        if game_round.status not in ('active', 'voting'):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='Voting is closed for this round.'
            )
        if target_submission_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail='target_submission_id is required.'
            )
        target_sub = (
            db.query(Submission)
            .filter(Submission.id == target_submission_id, Submission.round_id == game_round.id)
            .first()
        )
        if not target_sub:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Submission not found.')
        if target_sub.player_id == voter.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='You cannot vote for your own caption.',
            )
        vote = Vote(
            round_id=game_round.id, voter_id=voter.id, target_submission_id=target_sub.id
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f'Mode {game_round.mode} does not accept votes.',
        )

    db.add(vote)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='You have already voted in this round.',
        )

    db.refresh(vote)
    public_state = serialize_public_round(db, game_round)
    await manager.broadcast_room(
        game_round.event.room_code,
        {
            'type': 'round_updated',
            'round': public_state.model_dump(mode='json'),
        },
    )
    return vote


async def set_round_phase(db: Session, game_round: GameRound, new_status: str) -> PublicRoundState:
    if game_round.status == 'ended':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail='Cannot modify an already ended round.'
        )
    game_round.status = new_status
    if new_status == 'voting':
        # Reset voting window timer slightly so players have time to vote on captions
        game_round.ends_at = _utcnow() + timedelta(seconds=30)
    db.commit()
    db.refresh(game_round)
    public_state = serialize_public_round(db, game_round)
    await manager.broadcast_room(
        game_round.event.room_code,
        {
            'type': 'round_updated',
            'round': public_state.model_dump(mode='json'),
        },
    )
    return public_state


async def end_round_and_score(db: Session, game_round: GameRound) -> RoundResultResponse:
    if game_round.status == 'ended':
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail='This round has already been finalized.'
        )

    cancel_round_timer(game_round.id)

    handler = get_mode_handler(game_round.mode)
    result_data = handler.evaluate_round(db, game_round)

    game_round.status = 'ended'
    game_round.ended_at = _utcnow()
    db.commit()
    db.refresh(game_round)

    result = RoundResultResponse(
        round_id=game_round.id,
        mode=game_round.mode,
        status=game_round.status,
        **result_data,
    )
    leaderboard = build_leaderboard(db, game_round.event)

    await manager.broadcast_room(
        game_round.event.room_code,
        {
            'type': 'round_ended',
            'result': result.model_dump(mode='json'),
            'leaderboard': leaderboard.model_dump(mode='json'),
        },
    )
    return result
