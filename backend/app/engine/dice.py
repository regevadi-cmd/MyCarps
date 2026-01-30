from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Optional


@dataclass(frozen=True)
class DiceRoll:
    die1: int
    die2: int
    total: int
    is_hard: bool


class Dice:
    def __init__(self, seed: Optional[int] = None) -> None:
        self._rng = random.Random(seed)

    def seed(self, seed: Optional[int]) -> None:
        self._rng.seed(seed)

    def roll(self) -> DiceRoll:
        d1 = self._rng.randint(1, 6)
        d2 = self._rng.randint(1, 6)
        return DiceRoll(die1=d1, die2=d2, total=d1 + d2, is_hard=d1 == d2)
