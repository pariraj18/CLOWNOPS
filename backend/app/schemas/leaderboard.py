from typing import List
from pydantic import BaseModel


class TeamScoreEntry(BaseModel):
    rank: int
    team_id: int
    team_name: str
    color_hex: str
    member_count: int
    total_points: int


class PlayerScoreEntry(BaseModel):
    rank: int
    player_id: int
    nickname: str
    team_name: str | None = None
    total_points: int


class RoundScoreEntry(BaseModel):
    round_id: int
    round_number: int
    mode: str
    total_points_awarded: int


class LeaderboardResponse(BaseModel):
    event_id: int
    room_code: str
    event_status: str
    team_scores: List[TeamScoreEntry]
    player_scores: List[PlayerScoreEntry]
    round_breakdown: List[RoundScoreEntry]
