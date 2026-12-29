from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


GameModeLiteral = Literal['save_the_launch', 'who_did_it', 'meme_mayhem', 'chaos_wheel']


class StartRoundRequest(BaseModel):
    mode: GameModeLiteral
    duration_seconds: int = Field(default=60, ge=15, le=300)


class SubmitAnswerRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=500)

    @field_validator('content')
    @classmethod
    def clean_content(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError('Submission cannot be empty')
        return cleaned


class SubmitVoteRequest(BaseModel):
    target_player_id: Optional[int] = None
    target_submission_id: Optional[int] = None


class PublicRoundState(BaseModel):
    id: int
    event_id: int
    round_number: int
    mode: str
    status: str
    duration_seconds: int
    started_at: datetime
    ends_at: datetime
    ended_at: Optional[datetime] = None
    remaining_seconds: int
    mission_title: Optional[str] = None
    prompt_text: Optional[str] = None
    options: List[str] = Field(default_factory=list)
    submission_count: int = 0
    vote_count: int = 0
    anonymous_submissions: List[Dict[str, Any]] = Field(default_factory=list)
    suspects: List[Dict[str, Any]] = Field(default_factory=list)


class PrivatePlayerRoundState(BaseModel):
    round_id: int
    role_name: Optional[str] = None
    private_clue: Optional[str] = None
    is_chaos_agent: bool = False
    has_submitted: bool = False
    team_has_submitted: bool = False
    has_voted: bool = False
    my_submission: Optional[str] = None


class RoundResultResponse(BaseModel):
    round_id: int
    mode: str
    status: str
    summary: str
    correct_answer: Optional[str] = None
    revealed_chaos_agents: List[Dict[str, Any]] = Field(default_factory=list)
    winning_submissions: List[Dict[str, Any]] = Field(default_factory=list)
    submissions: List[Dict[str, Any]] = Field(default_factory=list)
    score_awards: List[Dict[str, Any]] = Field(default_factory=list)
