from __future__ import annotations

from typing import Dict

from .engine.game import GameState


class GameStore:
    def __init__(self) -> None:
        self._games: Dict[str, GameState] = {}

    def create(self, game: GameState) -> GameState:
        self._games[game.id] = game
        return game

    def get(self, game_id: str) -> GameState:
        if game_id not in self._games:
            raise KeyError("Game not found")
        return self._games[game_id]

    def delete(self, game_id: str) -> None:
        if game_id in self._games:
            del self._games[game_id]


game_store = GameStore()
