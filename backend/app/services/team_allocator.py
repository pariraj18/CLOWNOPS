import secrets
from typing import List, Tuple

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models import Event, Player, Team, TeamMember

TEAM_CATALOG: List[Tuple[str, str]] = [
    ('Ctrl Freaks', '#8b5cf6'),      # Purple
    ('Bug Slayers', '#a3e635'),      # Lime
    ('Chaos Crew', '#f97316'),       # Orange
    ('Debuggers', '#38bdf8'),        # Sky
    ('No Clue Club', '#c084fc'),     # Violet
    ('Meme Machines', '#fb923c'),    # Tangerine
    ('Coffee Overflow', '#facc15'),  # Amber
    ('404 Squad', '#4ade80'),        # Mint
    ('Merge Conflicts', '#f472b6'),  # Magenta
    ('Hotfix Heroes', '#a78bfa'),    # Lavender
    ('Ping Ninjas', '#2dd4bf'),      # Teal
    ('Tab Hoarders', '#fb7185'),     # Coral
]


def _team_identity(index: int) -> Tuple[str, str]:
    if index < len(TEAM_CATALOG):
        return TEAM_CATALOG[index]
    base_name, color = TEAM_CATALOG[index % len(TEAM_CATALOG)]
    suffix = (index // len(TEAM_CATALOG)) + 1
    return f'{base_name} #{suffix}', color


def allocate_teams_once(db: Session, event: Event) -> List[Team]:
    """Randomly and evenly distribute all joined players into locked teams exactly once."""
    if event.teams_allocated:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Teams have already been allocated and cannot be reshuffled.',
        )

    players = db.query(Player).filter(Player.event_id == event.id).order_by(Player.id.asc()).all()
    if len(players) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='At least 2 players are required to allocate balanced teams.',
        )

    # Cap team count so no team ends up empty and sizes differ by at most 1.
    target_teams = max(2, min(event.team_count, len(players)))

    rng = secrets.SystemRandom()
    shuffled_players = list(players)
    rng.shuffle(shuffled_players)

    created_teams: List[Team] = []
    for idx in range(target_teams):
        name, color = _team_identity(idx)
        team = Team(event_id=event.id, name=name, color_hex=color)
        db.add(team)
        created_teams.append(team)

    db.flush()

    # Round-robin distribution after cryptographic shuffle guarantees |size_a - size_b| <= 1.
    for position, player in enumerate(shuffled_players):
        assigned_team = created_teams[position % target_teams]
        db.add(
            TeamMember(
                event_id=event.id,
                team_id=assigned_team.id,
                player_id=player.id,
            )
        )

    event.teams_allocated = True
    event.status = 'active'
    db.commit()

    for team in created_teams:
        db.refresh(team)
    return created_teams
