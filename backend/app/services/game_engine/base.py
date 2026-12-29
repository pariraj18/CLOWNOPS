import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from sqlalchemy.orm import Session

from app.models import GameRound, Mission, Player, PlayerRole, Submission, Vote


class BaseGameModeHandler(ABC):
    mode_key: str

    @abstractmethod
    def setup_round(self, db: Session, game_round: GameRound, mission: Mission, players: List[Player]) -> None:
        """Assign any round-specific roles or private clues."""

    @abstractmethod
    def evaluate_round(self, db: Session, game_round: GameRound) -> Dict[str, Any]:
        """Compute winners, create Score rows, and return reveal summary."""

    @staticmethod
    def parse_json_list(raw: str | None) -> List[str]:
        if not raw:
            return []
        try:
            data = json.loads(raw)
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []

    @staticmethod
    def get_public_extras(
        db: Session, game_round: GameRound, players: List[Player]
    ) -> Dict[str, Any]:
        return {'anonymous_submissions': [], 'suspects': []}
