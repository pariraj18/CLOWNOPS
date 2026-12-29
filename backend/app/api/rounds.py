from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_event_by_code, require_host, require_player
from app.database.session import get_db
from app.models import Event, GameRound, Player
from app.schemas.game import (
    PrivatePlayerRoundState,
    PublicRoundState,
    RoundResultResponse,
    StartRoundRequest,
    SubmitAnswerRequest,
    SubmitVoteRequest,
)
from app.services.game_engine import get_mode_handler
from app.services.round_service import (
    end_round_and_score,
    get_private_player_state,
    serialize_public_round,
    set_round_phase,
    start_round,
    submit_answer,
    submit_vote,
)

router = APIRouter(prefix='/api', tags=['rounds'])


def _get_round_or_404(round_id: int, db: Session) -> GameRound:
    game_round = db.query(GameRound).filter(GameRound.id == round_id).first()
    if not game_round:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Game round not found.')
    return game_round


@router.get('/events/{room_code}/current-round', response_model=PublicRoundState | None)
def get_current_round(
    event: Event = Depends(get_event_by_code), db: Session = Depends(get_db)
):
    game_round = (
        db.query(GameRound)
        .filter(GameRound.event_id == event.id)
        .order_by(GameRound.round_number.desc())
        .first()
    )
    if not game_round:
        return None
    return serialize_public_round(db, game_round)


@router.post(
    '/events/{room_code}/rounds/start',
    response_model=PublicRoundState,
    status_code=status.HTTP_201_CREATED,
)
async def host_start_round(
    payload: StartRoundRequest,
    event: Event = Depends(require_host),
    db: Session = Depends(get_db),
):
    game_round = await start_round(db, event, payload.mode, payload.duration_seconds)
    return serialize_public_round(db, game_round)


@router.get('/rounds/{round_id}/me', response_model=PrivatePlayerRoundState)
def get_my_round_state(
    round_id: int,
    player: Player = Depends(require_player),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if player.event_id != game_round.event_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='You do not belong to this event room.',
        )
    return get_private_player_state(db, game_round, player)


@router.post('/rounds/{round_id}/submit', status_code=status.HTTP_201_CREATED)
async def player_submit_answer(
    round_id: int,
    payload: SubmitAnswerRequest,
    player: Player = Depends(require_player),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if player.event_id != game_round.event_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='You do not belong to this event room.',
        )
    submission = await submit_answer(db, game_round, player, payload.content)
    return {'id': submission.id, 'round_id': game_round.id, 'status': 'submitted'}


@router.post('/rounds/{round_id}/vote', status_code=status.HTTP_201_CREATED)
async def player_submit_vote(
    round_id: int,
    payload: SubmitVoteRequest,
    player: Player = Depends(require_player),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if player.event_id != game_round.event_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail='You do not belong to this event room.',
        )
    vote = await submit_vote(
        db, game_round, player, payload.target_player_id, payload.target_submission_id
    )
    return {'id': vote.id, 'round_id': game_round.id, 'status': 'voted'}


@router.post('/events/{room_code}/rounds/{round_id}/voting', response_model=PublicRoundState)
async def host_open_voting(
    round_id: int,
    event: Event = Depends(require_host),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if game_round.event_id != event.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Round room mismatch.')
    return await set_round_phase(db, game_round, 'voting')


@router.post('/events/{room_code}/rounds/{round_id}/reveal', response_model=PublicRoundState)
async def host_reveal_responses(
    round_id: int,
    event: Event = Depends(require_host),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if game_round.event_id != event.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Round room mismatch.')
    return await set_round_phase(db, game_round, 'revealed')


@router.post('/events/{room_code}/rounds/{round_id}/end', response_model=RoundResultResponse)
async def host_end_round(
    round_id: int,
    event: Event = Depends(require_host),
    db: Session = Depends(get_db),
):
    game_round = _get_round_or_404(round_id, db)
    if game_round.event_id != event.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Round room mismatch.')
    return await end_round_and_score(db, game_round)


@router.get('/rounds/{round_id}/results', response_model=RoundResultResponse)
def get_round_results(round_id: int, db: Session = Depends(get_db)):
    game_round = _get_round_or_404(round_id, db)
    if game_round.status != 'ended':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Results are only available after the round ends.',
        )
    handler = get_mode_handler(game_round.mode)
    # Reconstruct read-only summary from stored submissions/roles/scores without duplicating scores
    mission = game_round.mission
    from app.models import PlayerRole, Score, Submission

    submissions = db.query(Submission).filter(Submission.round_id == game_round.id).all()
    scores = db.query(Score).filter(Score.round_id == game_round.id).all()
    roles = db.query(PlayerRole).filter(PlayerRole.round_id == game_round.id).all()
    revealed_agents = [
        {
            'player_id': r.player_id,
            'nickname': r.player.nickname if r.player else f'Player {r.player_id}',
        }
        for r in roles
        if r.is_chaos_agent
    ]
    return RoundResultResponse(
        round_id=game_round.id,
        mode=game_round.mode,
        status=game_round.status,
        summary=f'Round #{game_round.round_number} ({handler.mode_key}) completed.',
        correct_answer=mission.correct_answer if mission else None,
        revealed_chaos_agents=revealed_agents,
        winning_submissions=[],
        submissions=[
            {
                'submission_id': s.id,
                'player_id': s.player_id,
                'nickname': s.player.nickname if s.player else None,
                'team_name': s.team.name if s.team else None,
                'content': s.content,
                'is_correct': s.is_correct,
            }
            for s in submissions
        ],
        score_awards=[
            {
                'player_id': sc.player_id,
                'team_id': sc.team_id,
                'points': sc.points,
                'reason': sc.reason,
            }
            for sc in scores
        ],
    )
