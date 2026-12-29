from typing import Dict, List

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Event, GameRound, Player, Score, Team, TeamMember
from app.schemas.leaderboard import (
    LeaderboardResponse,
    PlayerScoreEntry,
    RoundScoreEntry,
    TeamScoreEntry,
)


def _assign_dense_ranks(items: List[dict], key: str = 'total_points') -> List[dict]:
    """Assign competition ranks (1, 1, 3...) properly handling ties."""
    last_score = None
    current_rank = 0
    for idx, item in enumerate(items, start=1):
        score = item[key]
        if score != last_score:
            current_rank = idx
            last_score = score
        item['rank'] = current_rank
    return items


def build_leaderboard(db: Session, event: Event) -> LeaderboardResponse:
    teams = db.query(Team).filter(Team.event_id == event.id).order_by(Team.id.asc()).all()
    players = db.query(Player).filter(Player.event_id == event.id).order_by(Player.id.asc()).all()
    memberships = db.query(TeamMember).filter(TeamMember.event_id == event.id).all()

    player_to_team: Dict[int, Team] = {}
    team_by_id = {team.id: team for team in teams}
    team_member_counts: Dict[int, int] = {team.id: 0 for team in teams}

    for tm in memberships:
        if tm.team_id in team_by_id:
            player_to_team[tm.player_id] = team_by_id[tm.team_id]
            team_member_counts[tm.team_id] += 1

    # Aggregate player scores
    player_score_rows = (
        db.query(Score.player_id, func.coalesce(func.sum(Score.points), 0))
        .filter(Score.event_id == event.id, Score.player_id.isnot(None))
        .group_by(Score.player_id)
        .all()
    )
    player_points_map: Dict[int, int] = {pid: int(total) for pid, total in player_score_rows}

    # Aggregate direct team scores (such as team bonuses) + member individual scores
    team_points_map: Dict[int, int] = {team.id: 0 for team in teams}
    direct_team_rows = (
        db.query(Score.team_id, func.coalesce(func.sum(Score.points), 0))
        .filter(Score.event_id == event.id, Score.team_id.isnot(None))
        .group_by(Score.team_id)
        .all()
    )
    for tid, total in direct_team_rows:
        if tid in team_points_map:
            team_points_map[tid] += int(total)

    # Also include individual-only scores (where Score.team_id is NULL) into the player's team total
    untagged_player_rows = (
        db.query(Score.player_id, func.coalesce(func.sum(Score.points), 0))
        .filter(Score.event_id == event.id, Score.player_id.isnot(None), Score.team_id.is_(None))
        .group_by(Score.player_id)
        .all()
    )
    for pid, total in untagged_player_rows:
        team = player_to_team.get(pid)
        if team:
            team_points_map[team.id] += int(total)

    team_items = [
        {
            'team_id': team.id,
            'team_name': team.name,
            'color_hex': team.color_hex,
            'member_count': team_member_counts.get(team.id, 0),
            'total_points': team_points_map.get(team.id, 0),
        }
        for team in teams
    ]
    team_items.sort(key=lambda x: (-x['total_points'], x['team_name']))
    _assign_dense_ranks(team_items)

    player_items = [
        {
            'player_id': player.id,
            'nickname': player.nickname,
            'team_name': player_to_team[player.id].name if player.id in player_to_team else None,
            'total_points': player_points_map.get(player.id, 0),
        }
        for player in players
    ]
    player_items.sort(key=lambda x: (-x['total_points'], x['nickname'].lower()))
    _assign_dense_ranks(player_items)

    rounds = (
        db.query(GameRound)
        .filter(GameRound.event_id == event.id)
        .order_by(GameRound.round_number.asc())
        .all()
    )
    round_score_rows = (
        db.query(Score.round_id, func.coalesce(func.sum(Score.points), 0))
        .filter(Score.event_id == event.id)
        .group_by(Score.round_id)
        .all()
    )
    round_totals = {rid: int(total) for rid, total in round_score_rows}
    round_breakdown = [
        RoundScoreEntry(
            round_id=r.id,
            round_number=r.round_number,
            mode=r.mode,
            total_points_awarded=round_totals.get(r.id, 0),
        )
        for r in rounds
    ]

    return LeaderboardResponse(
        event_id=event.id,
        room_code=event.room_code,
        event_status=event.status,
        team_scores=[TeamScoreEntry(**item) for item in team_items],
        player_scores=[PlayerScoreEntry(**item) for item in player_items],
        round_breakdown=round_breakdown,
    )
