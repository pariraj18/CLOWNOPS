from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class CreateEventRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    host_nickname: str = Field(..., min_length=2, max_length=50)
    team_count: int = Field(default=4, ge=2, le=16)

    @field_validator('name', 'host_nickname')
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('Field cannot be blank')
        return cleaned


class JoinEventRequest(BaseModel):
    room_code: str = Field(..., min_length=6, max_length=6)
    nickname: str = Field(..., min_length=2, max_length=40)

    @field_validator('room_code')
    @classmethod
    def validate_room_code(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned.isdigit() or len(cleaned) != 6:
            raise ValueError('Room code must be a 6-digit number')
        return cleaned

    @field_validator('nickname')
    @classmethod
    def clean_nickname(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError('Nickname must be at least 2 characters')
        return cleaned


class ReconnectRequest(BaseModel):
    session_token: str = Field(..., min_length=16, max_length=128)


class TeamSummary(BaseModel):
    id: int
    name: str
    color_hex: str
    member_count: int = 0
    members: List[str] = Field(default_factory=list)


class PlayerSummary(BaseModel):
    id: int
    nickname: str
    is_connected: bool
    team_id: Optional[int] = None
    team_name: Optional[str] = None
    team_color: Optional[str] = None


class EventResponse(BaseModel):
    id: int
    name: str
    host_nickname: str
    room_code: str
    status: str
    teams_allocated: bool
    team_count: int
    participant_count: int
    created_at: datetime


class CreateEventResponse(BaseModel):
    event: EventResponse
    host_token: str


class PlayerSessionResponse(BaseModel):
    player: PlayerSummary
    event: EventResponse
    session_token: str


class EventDetailResponse(BaseModel):
    event: EventResponse
    participants: List[PlayerSummary]
    teams: List[TeamSummary]
    current_round_id: Optional[int] = None
