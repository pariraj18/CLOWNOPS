from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_event_by_code
from app.database.session import get_db
from app.models import Event
from app.schemas.leaderboard import LeaderboardResponse
from app.services.scoring_service import build_leaderboard

router = APIRouter(prefix='/api', tags=['leaderboard'])


@router.get('/events/{room_code}/leaderboard', response_model=LeaderboardResponse)
def get_event_leaderboard(
    event: Event = Depends(get_event_by_code),
    db: Session = Depends(get_db),
):
    return build_leaderboard(db, event)


@router.get('/events/{room_code}/scores/teams')
def get_team_scores(
    event: Event = Depends(get_event_by_code),
    db: Session = Depends(get_db),
):
    return build_leaderboard(db, event).team_scores


@router.get('/events/{room_code}/scores/players')
def get_player_scores(
    event: Event = Depends(get_event_by_code),
    db: Session = Depends(get_db),
):
    return build_leaderboard(db, event).player_scores
