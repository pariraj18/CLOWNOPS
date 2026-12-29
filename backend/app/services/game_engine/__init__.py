from typing import Dict

from app.services.game_engine.base import BaseGameModeHandler
from app.services.game_engine.chaos_wheel import ChaosWheelHandler
from app.services.game_engine.meme_mayhem import MemeMayhemHandler
from app.services.game_engine.save_the_launch import SaveTheLaunchHandler
from app.services.game_engine.who_did_it import WhoDidItHandler

MODE_HANDLERS: Dict[str, BaseGameModeHandler] = {
    'save_the_launch': SaveTheLaunchHandler(),
    'who_did_it': WhoDidItHandler(),
    'meme_mayhem': MemeMayhemHandler(),
    'chaos_wheel': ChaosWheelHandler(),
}


def get_mode_handler(mode: str) -> BaseGameModeHandler:
    handler = MODE_HANDLERS.get(mode)
    if handler is None:
        raise ValueError(f'Unsupported game mode: {mode}')
    return handler
