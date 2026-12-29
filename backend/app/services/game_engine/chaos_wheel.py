from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models import GameRound, Mission, Player, Score, Submission
from app.services.game_engine.base import BaseGameModeHandler


class ChaosWheelHandler(BaseGameModeHandler):
    mode_key = 'chaos_wheel'

    def setup_round(
        self, db: Session, game_round: GameRound, mission: Mission, players: List[Player]
    ) -> None:
        return None

    @staticmethod
    def get_public_extras(
        db: Session, game_round: GameRound, players: List[Player]
    ) -> Dict[str, Any]:
        submissions = (
            db.query(Submission)
            .filter(Submission.round_id == game_round.id)
            .order_by(Submission.submitted_at.asc())
            .all()
        )
        if game_round.status in ('revealed', 'ended'):
            items = [
                {
                    'submission_id': s.id,
                    'nickname': s.player.nickname if s.player else f'Player {s.player_id}',
                    'content': s.content,
                }
                for s in submissions
            ]
        else:
            items = [
                {'submission_id': s.id, 'content': s.content} for s in submissions
            ]
        return {'anonymous_submissions': items, 'suspects': []}

    def evaluate_round(self, db: Session, game_round: GameRound) -> Dict[str, Any]:
        submissions = (
            db.query(Submission)
            .filter(Submission.round_id == game_round.id)
            .order_by(Submission.submitted_at.asc())
            .all()
        )

        score_awards: List[Dict[str, Any]] = []
        for sub in submissions:
            if not sub.content.strip():
                continue
            nickname = sub.player.nickname if sub.player else f'Player {sub.player_id}'
            db.add(
                Score(
                    event_id=game_round.event_id,
                    round_id=game_round.id,
                    player_id=sub.player_id,
                    team_id=None,
                    points=30,
                    reason='Chaos Wheel: challenge completed',
                )
            )
            score_awards.append(
                {
                    'player_id': sub.player_id,
                    'nickname': nickname,
                    'points': 30,
                    'reason': 'Completed Chaos Wheel challenge',
                }
            )

        db.flush()
        return {
            'summary': f'{len(score_awards)} player(s) survived the Chaos Wheel (+30 pts each)!',
            'correct_answer': None,
            'revealed_chaos_agents': [],
            'winning_submissions': [],
            'submissions': [
                {
                    'submission_id': s.id,
                    'player_id': s.player_id,
                    'nickname': s.player.nickname if s.player else f'Player {s.player_id}',
                    'content': s.content,
                }
                for s in submissions
            ],
            'score_awards': score_awards,
        }
