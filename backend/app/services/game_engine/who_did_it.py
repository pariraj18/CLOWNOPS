import secrets
from collections import Counter
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models import GameRound, Mission, Player, PlayerRole, Score, Vote
from app.services.game_engine.base import BaseGameModeHandler


class WhoDidItHandler(BaseGameModeHandler):
    mode_key = 'who_did_it'

    def setup_round(
        self, db: Session, game_round: GameRound, mission: Mission, players: List[Player]
    ) -> None:
        if not players:
            return

        clues = self.parse_json_list(mission.clues_json)
        if not clues:
            clues = ['Watch who avoids eye contact when deployment logs are mentioned.']

        # ~10% Chaos Agents for large rooms, minimum 1.
        agent_count = max(1, min(len(players) // 10 or 1, len(players) - 1)) if len(players) > 1 else 1
        rng = secrets.SystemRandom()
        agent_ids = {p.id for p in rng.sample(players, k=agent_count)}

        for idx, player in enumerate(players):
            is_agent = player.id in agent_ids
            if is_agent:
                role_name = 'Chaos Agent'
                private_clue = (
                    'SECRET: You are the Chaos Agent! Blend in, deflect blame, and avoid getting caught.'
                )
            else:
                role_name = 'Detective'
                private_clue = clues[idx % len(clues)]

            db.add(
                PlayerRole(
                    round_id=game_round.id,
                    player_id=player.id,
                    role_name=role_name,
                    private_clue=private_clue,
                    is_chaos_agent=is_agent,
                )
            )
        db.flush()

    @staticmethod
    def get_public_extras(
        db: Session, game_round: GameRound, players: List[Player]
    ) -> Dict[str, Any]:
        # Suspects list NEVER includes is_chaos_agent!
        return {
            'anonymous_submissions': [],
            'suspects': [{'player_id': p.id, 'nickname': p.nickname} for p in players],
        }

    def evaluate_round(self, db: Session, game_round: GameRound) -> Dict[str, Any]:
        roles = db.query(PlayerRole).filter(PlayerRole.round_id == game_round.id).all()
        votes = db.query(Vote).filter(Vote.round_id == game_round.id).all()

        agent_roles = [r for r in roles if r.is_chaos_agent]
        agent_ids = {r.player_id for r in agent_roles}
        player_map = {
            p.id: p
            for p in db.query(Player).filter(Player.event_id == game_round.event_id).all()
        }

        vote_counts = Counter(v.target_player_id for v in votes if v.target_player_id is not None)
        max_votes = max(vote_counts.values()) if vote_counts else 0
        top_suspects = {pid for pid, cnt in vote_counts.items() if cnt == max_votes and max_votes > 0}

        score_awards: List[Dict[str, Any]] = []

        # +40 for every player who correctly voted for a Chaos Agent
        for vote in votes:
            if vote.target_player_id in agent_ids:
                voter = player_map.get(vote.voter_id)
                db.add(
                    Score(
                        event_id=game_round.event_id,
                        round_id=game_round.id,
                        player_id=vote.voter_id,
                        team_id=None,
                        points=40,
                        reason='Who Did It: spotted the Chaos Agent',
                    )
                )
                score_awards.append(
                    {
                        'player_id': vote.voter_id,
                        'nickname': voter.nickname if voter else f'Player {vote.voter_id}',
                        'points': 40,
                        'reason': 'Identified Chaos Agent',
                    }
                )

        # +50 for any Chaos Agent who fooled the room (not the top-voted suspect)
        fooled_count = 0
        for agent_id in agent_ids:
            if agent_id not in top_suspects:
                fooled_count += 1
                agent = player_map.get(agent_id)
                db.add(
                    Score(
                        event_id=game_round.event_id,
                        round_id=game_round.id,
                        player_id=agent_id,
                        team_id=None,
                        points=50,
                        reason='Who Did It: Chaos Agent fooled the room',
                    )
                )
                score_awards.append(
                    {
                        'player_id': agent_id,
                        'nickname': agent.nickname if agent else f'Player {agent_id}',
                        'points': 50,
                        'reason': 'Fooled the room as Chaos Agent',
                    }
                )

        db.flush()
        revealed_agents = [
            {
                'player_id': aid,
                'nickname': player_map[aid].nickname if aid in player_map else f'Player {aid}',
                'votes_received': vote_counts.get(aid, 0),
                'escaped': aid not in top_suspects,
            }
            for aid in sorted(agent_ids)
        ]

        summary = (
            f'Chaos Agent(s) revealed! {fooled_count} agent(s) escaped capture.'
            if revealed_agents
            else 'Mystery round concluded.'
        )
        return {
            'summary': summary,
            'correct_answer': None,
            'revealed_chaos_agents': revealed_agents,
            'winning_submissions': [],
            'submissions': [],
            'score_awards': score_awards,
        }
