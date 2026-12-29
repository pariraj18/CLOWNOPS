from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models import GameRound, Mission, Player, PlayerRole, Score, Submission
from app.services.game_engine.base import BaseGameModeHandler


class SaveTheLaunchHandler(BaseGameModeHandler):
    mode_key = 'save_the_launch'

    def setup_round(
        self, db: Session, game_round: GameRound, mission: Mission, players: List[Player]
    ) -> None:
        clues = self.parse_json_list(mission.clues_json)
        if not clues:
            clues = ['Coordinate with your teammates to choose the best launch fix.']

        for idx, player in enumerate(players):
            clue = clues[idx % len(clues)]
            db.add(
                PlayerRole(
                    round_id=game_round.id,
                    player_id=player.id,
                    role_name='Launch Responder',
                    private_clue=clue,
                    is_chaos_agent=False,
                )
            )
        db.flush()

    def evaluate_round(self, db: Session, game_round: GameRound) -> Dict[str, Any]:
        mission = game_round.mission
        correct_answer = (mission.correct_answer or '').strip()

        submissions = (
            db.query(Submission)
            .filter(Submission.round_id == game_round.id)
            .order_by(Submission.submitted_at.asc())
            .all()
        )

        correct_subs: List[Submission] = []
        for sub in submissions:
            matched = bool(correct_answer) and sub.content.strip().lower() == correct_answer.lower()
            sub.is_correct = matched
            if matched:
                correct_subs.append(sub)

        score_awards: List[Dict[str, Any]] = []
        fastest_team_id = correct_subs[0].team_id if correct_subs else None

        for sub in correct_subs:
            if sub.team_id is None:
                continue
            team_name = sub.team.name if sub.team else f'Team {sub.team_id}'
            db.add(
                Score(
                    event_id=game_round.event_id,
                    round_id=game_round.id,
                    team_id=sub.team_id,
                    player_id=None,
                    points=100,
                    reason='Save the Launch: correct solution',
                )
            )
            score_awards.append(
                {
                    'team_id': sub.team_id,
                    'team_name': team_name,
                    'points': 100,
                    'reason': 'Correct launch fix',
                }
            )

            if sub.team_id == fastest_team_id:
                db.add(
                    Score(
                        event_id=game_round.event_id,
                        round_id=game_round.id,
                        team_id=sub.team_id,
                        player_id=None,
                        points=30,
                        reason='Save the Launch: fastest correct team bonus',
                    )
                )
                score_awards.append(
                    {
                        'team_id': sub.team_id,
                        'team_name': team_name,
                        'points': 30,
                        'reason': 'Fastest correct squad bonus',
                    }
                )

        db.flush()
        summary = (
            f'{len(correct_subs)} squad(s) saved the launch!'
            if correct_subs
            else 'No squad shipped the right fix in time—production melted!'
        )
        return {
            'summary': summary,
            'correct_answer': correct_answer,
            'revealed_chaos_agents': [],
            'winning_submissions': [],
            'submissions': [
                {
                    'id': s.id,
                    'team_id': s.team_id,
                    'team_name': s.team.name if s.team else None,
                    'content': s.content,
                    'is_correct': s.is_correct,
                }
                for s in submissions
            ],
            'score_awards': score_awards,
        }
