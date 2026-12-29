from collections import Counter
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models import GameRound, Mission, Player, Score, Submission, Vote
from app.services.game_engine.base import BaseGameModeHandler


class MemeMayhemHandler(BaseGameModeHandler):
    mode_key = 'meme_mayhem'

    def setup_round(
        self, db: Session, game_round: GameRound, mission: Mission, players: List[Player]
    ) -> None:
        # Anonymous individual caption mode; no secret roles required.
        return None

    @staticmethod
    def get_public_extras(
        db: Session, game_round: GameRound, players: List[Player]
    ) -> Dict[str, Any]:
        submissions = (
            db.query(Submission)
            .filter(Submission.round_id == game_round.id)
            .order_by(Submission.id.asc())
            .all()
        )
        # Keep author anonymous during active/voting phases!
        return {
            'anonymous_submissions': [
                {'submission_id': s.id, 'content': s.content} for s in submissions
            ],
            'suspects': [],
        }

    def evaluate_round(self, db: Session, game_round: GameRound) -> Dict[str, Any]:
        submissions = db.query(Submission).filter(Submission.round_id == game_round.id).all()
        votes = db.query(Vote).filter(Vote.round_id == game_round.id).all()

        vote_counts = Counter(v.target_submission_id for v in votes if v.target_submission_id is not None)
        max_votes = max(vote_counts.values()) if vote_counts else 0

        winning_subs = (
            [s for s in submissions if vote_counts.get(s.id, 0) == max_votes and max_votes > 0]
            if submissions
            else []
        )
        # If nobody voted but captions exist, award no fake win or break cleanly.
        score_awards: List[Dict[str, Any]] = []
        for sub in winning_subs:
            nickname = sub.player.nickname if sub.player else f'Player {sub.player_id}'
            db.add(
                Score(
                    event_id=game_round.event_id,
                    round_id=game_round.id,
                    player_id=sub.player_id,
                    team_id=None,
                    points=50,
                    reason='Meme Mayhem: winning caption',
                )
            )
            score_awards.append(
                {
                    'player_id': sub.player_id,
                    'nickname': nickname,
                    'points': 50,
                    'reason': f'Winning caption ({max_votes} vote(s))',
                }
            )

        db.flush()
        ranked_subs = sorted(
            [
                {
                    'submission_id': s.id,
                    'player_id': s.player_id,
                    'nickname': s.player.nickname if s.player else f'Player {s.player_id}',
                    'content': s.content,
                    'votes': vote_counts.get(s.id, 0),
                }
                for s in submissions
            ],
            key=lambda item: -item['votes'],
        )
        winning_payload = [item for item in ranked_subs if item['votes'] == max_votes and max_votes > 0]
        summary = (
            f'{len(winning_payload)} winning meme caption(s) crowned with {max_votes} vote(s)!'
            if winning_payload
            else f'Meme Mayhem ended with {len(submissions)} caption(s) and {len(votes)} vote(s).'
        )
        return {
            'summary': summary,
            'correct_answer': None,
            'revealed_chaos_agents': [],
            'winning_submissions': winning_payload,
            'submissions': ranked_subs,
            'score_awards': score_awards,
        }
