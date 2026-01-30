from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Dict


class BetType(str, Enum):
    PASS_LINE = "pass_line"
    DONT_PASS = "dont_pass"
    COME = "come"
    DONT_COME = "dont_come"
    ODDS = "odds"
    FIELD = "field"
    PLACE = "place"
    HARDWAY = "hardway"


class BetStatus(str, Enum):
    ACTIVE = "active"
    RESOLVED = "resolved"


@dataclass
class Bet:
    id: str
    type: BetType
    amount: float
    status: BetStatus = BetStatus.ACTIVE
    point: Optional[int] = None
    number: Optional[int] = None
    parent_id: Optional[str] = None
    meta: Dict[str, str] = field(default_factory=dict)


PLACE_PAYOUTS = {
    4: (9, 5),
    5: (7, 5),
    6: (7, 6),
    8: (7, 6),
    9: (7, 5),
    10: (9, 5),
}

HARDWAY_PAYOUTS = {
    4: (7, 1),
    6: (9, 1),
    8: (9, 1),
    10: (7, 1),
}

ODDS_PAYOUTS = {
    4: (2, 1),
    5: (3, 2),
    6: (6, 5),
    8: (6, 5),
    9: (3, 2),
    10: (2, 1),
}

DONTS_ODDS_PAYOUTS = {
    4: (1, 2),
    5: (2, 3),
    6: (5, 6),
    8: (5, 6),
    9: (2, 3),
    10: (1, 2),
}


def payout_from_ratio(amount: float, ratio: tuple[int, int]) -> float:
    return amount * (ratio[0] / ratio[1])


def odds_payout(amount: float, point: int, is_dont: bool) -> float:
    ratio = DONTS_ODDS_PAYOUTS[point] if is_dont else ODDS_PAYOUTS[point]
    return payout_from_ratio(amount, ratio)


def place_payout(amount: float, number: int) -> float:
    return payout_from_ratio(amount, PLACE_PAYOUTS[number])


def hardway_payout(amount: float, number: int) -> float:
    return payout_from_ratio(amount, HARDWAY_PAYOUTS[number])
