from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class RulesConfig:
    max_odds_multiple: float = 3.0
    odds_scheme: str = "3-4-5x"  # "3-4-5x" or "flat"
    field_payout_2: int = 2
    field_payout_12: int = 2
    table_min: float = 5.0
    table_max: float = 1000.0

    def max_odds_for_point(self, point: Optional[int]) -> float:
        if point is None:
            return self.max_odds_multiple
        if self.odds_scheme == "3-4-5x":
            if point in (4, 10):
                return 3.0
            if point in (5, 9):
                return 4.0
            if point in (6, 8):
                return 5.0
        return self.max_odds_multiple

    def clamp_odds(self, base_amount: float, point: Optional[int]) -> float:
        return base_amount * self.max_odds_for_point(point)
