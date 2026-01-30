from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import uuid

from .bets import (
    Bet,
    BetStatus,
    BetType,
    hardway_payout,
    odds_payout,
    place_payout,
)
from .dice import Dice, DiceRoll
from .rules import RulesConfig


POINT_NUMBERS = (4, 5, 6, 8, 9, 10)
COMEOUT_WIN = (7, 11)
COMEOUT_LOSE = (2, 3, 12)
FIELD_WIN = (2, 3, 4, 9, 10, 11, 12)


@dataclass
class ResolvedBet:
    id: str
    type: BetType
    amount: float
    outcome: str  # win, lose, push
    payout: float
    profit: float
    message: str


@dataclass
class RollRecord:
    index: int
    die1: int
    die2: int
    total: int
    is_hard: bool
    point_before: Optional[int]
    point_after: Optional[int]


class GameState:
    def __init__(
        self,
        bankroll: float,
        rules: Optional[RulesConfig] = None,
        seed: Optional[int] = None,
        game_id: Optional[str] = None,
    ) -> None:
        self.id = game_id or str(uuid.uuid4())
        self.bankroll = bankroll
        self.rules = rules or RulesConfig()
        self.point: Optional[int] = None
        self.dice = Dice(seed=seed)
        self.bets: Dict[str, Bet] = {}
        self.roll_count = 0
        self.history: List[RollRecord] = []

    def to_state(self) -> Dict:
        return {
            "game_id": self.id,
            "bankroll": self.bankroll,
            "point": self.point,
            "bets": [self._bet_to_dict(bet) for bet in self.bets.values() if bet.status == BetStatus.ACTIVE],
            "roll_count": self.roll_count,
            "history": [record.__dict__ for record in self.history[-20:]],
            "rules": self.rules.__dict__,
        }

    def _bet_to_dict(self, bet: Bet) -> Dict:
        return {
            "id": bet.id,
            "type": bet.type.value,
            "amount": bet.amount,
            "point": bet.point,
            "number": bet.number,
            "parent_id": bet.parent_id,
            "meta": bet.meta,
        }

    def _new_bet_id(self) -> str:
        return str(uuid.uuid4())

    def place_bet(self, bet_type: BetType, amount: float, params: Dict) -> Bet:
        if amount <= 0:
            raise ValueError("Bet amount must be positive")
        if amount > self.bankroll:
            raise ValueError("Insufficient bankroll")
        if amount < self.rules.table_min or amount > self.rules.table_max:
            raise ValueError("Bet amount outside table limits")

        if bet_type in (BetType.COME, BetType.DONT_COME) and self.point is None:
            raise ValueError("Come and Don't Come bets are only allowed after a point is established")

        number = params.get("number")
        parent_id = params.get("parent_id")

        if bet_type in (BetType.PLACE, BetType.HARDWAY) and number not in POINT_NUMBERS:
            raise ValueError("Invalid number for bet")

        if bet_type == BetType.ODDS:
            if not parent_id or parent_id not in self.bets:
                raise ValueError("Odds bets must reference a valid parent bet")
            parent = self.bets[parent_id]
            if parent.type not in (BetType.PASS_LINE, BetType.DONT_PASS, BetType.COME, BetType.DONT_COME):
                raise ValueError("Odds can only be placed on Pass/Come or Don't Pass/Don't Come")
            if parent.point is None and parent.type in (BetType.COME, BetType.DONT_COME):
                raise ValueError("Odds for Come/Don't Come must wait until the bet has a point")
            if parent.type in (BetType.PASS_LINE, BetType.DONT_PASS) and self.point is None:
                raise ValueError("Odds for Pass/Don't Pass are allowed only after a point is established")
            max_odds = self.rules.clamp_odds(parent.amount, parent.point or self.point)
            if amount > max_odds:
                raise ValueError("Odds amount exceeds table maximum for this point")

        bet = Bet(
            id=self._new_bet_id(),
            type=bet_type,
            amount=amount,
            number=number,
            parent_id=parent_id,
        )
        self.bets[bet.id] = bet
        self.bankroll -= amount
        return bet

    def roll(self) -> Tuple[DiceRoll, List[ResolvedBet], List[str]]:
        dice_roll = self.dice.roll()
        self.roll_count += 1
        prev_point = self.point

        resolved: List[ResolvedBet] = []
        messages: List[str] = []
        parent_outcomes: Dict[str, str] = {}

        for bet in list(self.bets.values()):
            if bet.status != BetStatus.ACTIVE or bet.type == BetType.ODDS:
                continue
            result = self._resolve_bet(bet, dice_roll, prev_point)
            if result:
                resolved.append(result)
                messages.append(result.message)
                parent_outcomes[bet.id] = result.outcome

        self._update_point(prev_point, dice_roll.total)

        for bet in list(self.bets.values()):
            if bet.status != BetStatus.ACTIVE or bet.type != BetType.ODDS:
                continue
            outcome = parent_outcomes.get(bet.parent_id)
            if outcome:
                result = self._resolve_odds(bet, dice_roll, outcome)
                if result:
                    resolved.append(result)
                    messages.append(result.message)

        self.history.append(
            RollRecord(
                index=self.roll_count,
                die1=dice_roll.die1,
                die2=dice_roll.die2,
                total=dice_roll.total,
                is_hard=dice_roll.is_hard,
                point_before=prev_point,
                point_after=self.point,
            )
        )

        return dice_roll, resolved, messages

    def _update_point(self, prev_point: Optional[int], total: int) -> None:
        if prev_point is None:
            if total in POINT_NUMBERS:
                self.point = total
        else:
            if total == prev_point or total == 7:
                self.point = None

    def _resolve_bet(self, bet: Bet, dice_roll: DiceRoll, prev_point: Optional[int]) -> Optional[ResolvedBet]:
        total = dice_roll.total
        is_come_out = prev_point is None

        if bet.type == BetType.PASS_LINE:
            if is_come_out:
                if total in COMEOUT_WIN:
                    return self._win(bet, 1.0, "Pass Line wins on come-out")
                if total in COMEOUT_LOSE:
                    return self._lose(bet, "Pass Line loses on come-out")
                return None
            if total == prev_point:
                return self._win(bet, 1.0, "Pass Line wins on point")
            if total == 7:
                return self._lose(bet, "Pass Line loses on seven-out")
            return None

        if bet.type == BetType.DONT_PASS:
            if is_come_out:
                if total in (2, 3):
                    return self._win(bet, 1.0, "Don't Pass wins on come-out")
                if total in (7, 11):
                    return self._lose(bet, "Don't Pass loses on come-out")
                if total == 12:
                    return self._push(bet, "Don't Pass pushes on 12")
                return None
            if total == 7:
                return self._win(bet, 1.0, "Don't Pass wins on seven-out")
            if total == prev_point:
                return self._lose(bet, "Don't Pass loses on point")
            return None

        if bet.type == BetType.COME:
            if bet.point is None:
                if total in (7, 11):
                    return self._win(bet, 1.0, "Come wins on next roll")
                if total in (2, 3, 12):
                    return self._lose(bet, "Come loses on next roll")
                bet.point = total
                bet.meta["come_point"] = str(total)
                return None
            if total == bet.point:
                return self._win(bet, 1.0, f"Come wins on {bet.point}")
            if total == 7:
                return self._lose(bet, "Come loses on seven-out")
            return None

        if bet.type == BetType.DONT_COME:
            if bet.point is None:
                if total in (2, 3):
                    return self._win(bet, 1.0, "Don't Come wins on next roll")
                if total in (7, 11):
                    return self._lose(bet, "Don't Come loses on next roll")
                if total == 12:
                    return self._push(bet, "Don't Come pushes on 12")
                bet.point = total
                bet.meta["come_point"] = str(total)
                return None
            if total == 7:
                return self._win(bet, 1.0, "Don't Come wins on seven-out")
            if total == bet.point:
                return self._lose(bet, f"Don't Come loses on {bet.point}")
            return None

        if bet.type == BetType.FIELD:
            if total in FIELD_WIN:
                if total == 2:
                    return self._win(bet, float(self.rules.field_payout_2), "Field wins on 2")
                if total == 12:
                    return self._win(bet, float(self.rules.field_payout_12), "Field wins on 12")
                return self._win(bet, 1.0, "Field wins")
            return self._lose(bet, "Field loses")

        if bet.type == BetType.PLACE:
            if total == bet.number:
                payout = place_payout(bet.amount, bet.number)
                return self._win(bet, payout / bet.amount, f"Place {bet.number} wins")
            if total == 7:
                return self._lose(bet, f"Place {bet.number} loses on seven-out")
            return None

        if bet.type == BetType.HARDWAY:
            if total == 7:
                return self._lose(bet, f"Hard {bet.number} loses on 7")
            if total == bet.number:
                if dice_roll.is_hard:
                    payout = hardway_payout(bet.amount, bet.number)
                    return self._win(bet, payout / bet.amount, f"Hard {bet.number} hits")
                return self._lose(bet, f"Hard {bet.number} loses on easy {bet.number}")
            return None

        return None

    def _resolve_odds(self, bet: Bet, dice_roll: DiceRoll, parent_outcome: str) -> Optional[ResolvedBet]:
        parent = self.bets.get(bet.parent_id)
        if not parent:
            return None
        point = parent.point or self.point
        if not point:
            return None
        is_dont = parent.type in (BetType.DONT_PASS, BetType.DONT_COME)
        if parent_outcome == "win":
            if is_dont:
                payout = odds_payout(bet.amount, point, True)
                return self._win(bet, payout / bet.amount, "Odds win on seven-out")
            payout = odds_payout(bet.amount, point, False)
            return self._win(bet, payout / bet.amount, "Odds win on point")
        if parent_outcome == "lose":
            return self._lose(bet, "Odds lose")
        return None

    def _win(self, bet: Bet, multiplier: float, message: str) -> ResolvedBet:
        payout = bet.amount * multiplier
        self.bankroll += bet.amount + payout
        bet.status = BetStatus.RESOLVED
        return ResolvedBet(
            id=bet.id,
            type=bet.type,
            amount=bet.amount,
            outcome="win",
            payout=payout,
            profit=payout,
            message=message,
        )

    def _lose(self, bet: Bet, message: str) -> ResolvedBet:
        bet.status = BetStatus.RESOLVED
        return ResolvedBet(
            id=bet.id,
            type=bet.type,
            amount=bet.amount,
            outcome="lose",
            payout=0.0,
            profit=-bet.amount,
            message=message,
        )

    def _push(self, bet: Bet, message: str) -> ResolvedBet:
        self.bankroll += bet.amount
        bet.status = BetStatus.RESOLVED
        return ResolvedBet(
            id=bet.id,
            type=bet.type,
            amount=bet.amount,
            outcome="push",
            payout=0.0,
            profit=0.0,
            message=message,
        )
