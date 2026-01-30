from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple

from .bets import PLACE_PAYOUTS, HARDWAY_PAYOUTS, odds_payout, place_payout, hardway_payout, BetType, BetStatus
from .game import POINT_NUMBERS, GameState
from .rules import RulesConfig

WAYS = {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 5, 9: 4, 10: 3, 11: 2, 12: 1}
TOTAL_OUTCOMES = 36


def prob_total(total: int) -> float:
    return WAYS[total] / TOTAL_OUTCOMES


def pass_line_stats() -> Tuple[float, float, float, float]:
    ev = 0.0
    p_win = prob_total(7) + prob_total(11)
    p_lose = prob_total(2) + prob_total(3) + prob_total(12)
    ev += p_win * 1.0 + p_lose * -1.0

    for point in POINT_NUMBERS:
        p_point = prob_total(point)
        ways = WAYS[point]
        p_win_point = ways / (ways + 6)
        p_lose_point = 6 / (ways + 6)
        ev += p_point * (p_win_point * 1.0 + p_lose_point * -1.0)

    variance = 1.0 - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev
    return ev, variance, stdev, house_edge


def dont_pass_stats() -> Tuple[float, float, float, float]:
    ev = 0.0
    p_win = prob_total(2) + prob_total(3)
    p_lose = prob_total(7) + prob_total(11)
    p_push = prob_total(12)
    ev += p_win * 1.0 + p_lose * -1.0

    for point in POINT_NUMBERS:
        p_point = prob_total(point)
        ways = WAYS[point]
        p_win_point = 6 / (ways + 6)
        p_lose_point = ways / (ways + 6)
        ev += p_point * (p_win_point * 1.0 + p_lose_point * -1.0)

    variance = (1.0 - p_push) - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev
    return ev, variance, stdev, house_edge


def place_bet_stats(number: int) -> Tuple[float, float, float, float]:
    ways = WAYS[number]
    p_win = ways / (ways + 6)
    p_lose = 6 / (ways + 6)
    payout = place_payout(1.0, number)
    ev = p_win * payout + p_lose * -1.0
    variance = p_win * (payout ** 2) + p_lose * (1.0 ** 2) - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev
    return ev, variance, stdev, house_edge


def field_stats(field_payout_2: int, field_payout_12: int) -> Tuple[float, float, float, float]:
    ev = 0.0
    second_moment = 0.0
    for total, ways in WAYS.items():
        p = ways / TOTAL_OUTCOMES
        if total in (2, 3, 4, 9, 10, 11, 12):
            if total == 2:
                payout = field_payout_2
            elif total == 12:
                payout = field_payout_12
            else:
                payout = 1
            ev += p * payout
            second_moment += p * (payout ** 2)
        else:
            ev += p * -1
            second_moment += p * (1.0 ** 2)
    variance = second_moment - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev
    return ev, variance, stdev, house_edge


def hardway_stats(number: int) -> Tuple[float, float, float, float]:
    hard_ways = 1
    easy_ways = 2 if number in (4, 10) else 4
    p_win = hard_ways / (hard_ways + easy_ways + 6)
    p_lose = (easy_ways + 6) / (hard_ways + easy_ways + 6)
    payout = hardway_payout(1.0, number)
    ev = p_win * payout + p_lose * -1.0
    variance = p_win * (payout ** 2) + p_lose * (1.0 ** 2) - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev
    return ev, variance, stdev, house_edge


def pass_with_odds_stats(rules: RulesConfig, odds_multiple: Optional[float] = None) -> Tuple[float, float, float, float, float]:
    ev = 0.0
    second_moment = 0.0
    avg_wager = 1.0
    p_win = prob_total(7) + prob_total(11)
    p_lose = prob_total(2) + prob_total(3) + prob_total(12)
    ev += p_win * 1.0 + p_lose * -1.0
    second_moment += p_win * (1.0 ** 2) + p_lose * (1.0 ** 2)

    for point in POINT_NUMBERS:
        p_point = prob_total(point)
        odds_amt = odds_multiple if odds_multiple is not None else rules.max_odds_for_point(point)
        avg_wager += p_point * odds_amt
        ways = WAYS[point]
        p_win_point = ways / (ways + 6)
        p_lose_point = 6 / (ways + 6)
        odds_win = odds_payout(odds_amt, point, False)
        win_value = 1.0 + odds_win
        lose_value = -1.0 - odds_amt
        ev += p_point * (p_win_point * win_value + p_lose_point * lose_value)
        second_moment += p_point * (p_win_point * (win_value ** 2) + p_lose_point * (lose_value ** 2))

    variance = second_moment - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev / avg_wager
    return ev, variance, stdev, house_edge, avg_wager


def dont_pass_with_odds_stats(rules: RulesConfig, odds_multiple: Optional[float] = None) -> Tuple[float, float, float, float, float]:
    ev = 0.0
    second_moment = 0.0
    avg_wager = 1.0
    p_win = prob_total(2) + prob_total(3)
    p_lose = prob_total(7) + prob_total(11)
    p_push = prob_total(12)
    ev += p_win * 1.0 + p_lose * -1.0
    second_moment += p_win * (1.0 ** 2) + p_lose * (1.0 ** 2)

    for point in POINT_NUMBERS:
        p_point = prob_total(point)
        odds_amt = odds_multiple if odds_multiple is not None else rules.max_odds_for_point(point)
        avg_wager += p_point * odds_amt
        ways = WAYS[point]
        p_win_point = 6 / (ways + 6)
        p_lose_point = ways / (ways + 6)
        odds_win = odds_payout(odds_amt, point, True)
        win_value = 1.0 + odds_win
        lose_value = -1.0 - odds_amt
        ev += p_point * (p_win_point * win_value + p_lose_point * lose_value)
        second_moment += p_point * (p_win_point * (win_value ** 2) + p_lose_point * (lose_value ** 2))

    variance = second_moment - ev * ev
    stdev = math.sqrt(variance)
    house_edge = -ev / avg_wager
    return ev, variance, stdev, house_edge, avg_wager


@dataclass
class SimulationResult:
    bankroll_series: List[float]
    profit_series: List[float]
    total_wagered: float
    net_profit: float
    roi: float
    house_edge_estimate: float
    house_edge_ci: Tuple[float, float]
    variance: float
    stdev: float


def estimate_house_edge_ci(samples: List[float]) -> Tuple[float, float, float, float]:
    if not samples:
        return 0.0, 0.0, 0.0, 0.0
    mean = sum(samples) / len(samples)
    variance = sum((x - mean) ** 2 for x in samples) / max(len(samples) - 1, 1)
    stdev = math.sqrt(variance)
    se = stdev / math.sqrt(len(samples))
    ci_low = mean - 1.96 * se
    ci_high = mean + 1.96 * se
    return mean, variance, ci_low, ci_high


def apply_strategy(state: GameState, strategy: Dict, wager_tracker: List[float]) -> None:
    name = strategy.get("name", "pass_odds")
    base_bet = float(strategy.get("base_bet", 10))
    odds_multiple = float(strategy.get("odds_multiple", state.rules.max_odds_multiple))

    def place_if_missing(bet_type: BetType, amount: float, params: Dict) -> None:
        if amount <= 0:
            return
        if state.bankroll < amount:
            return
        bet = state.place_bet(bet_type, amount, params)
        wager_tracker.append(bet.amount)

    if name == "pass_odds":
        if not any(b.type == BetType.PASS_LINE and b.status == BetStatus.ACTIVE for b in state.bets.values()):
            place_if_missing(BetType.PASS_LINE, base_bet, {})
        if state.point is not None:
            for bet in state.bets.values():
                if bet.type == BetType.PASS_LINE and bet.status == BetStatus.ACTIVE:
                    has_odds = any(
                        o.type == BetType.ODDS and o.parent_id == bet.id and o.status == BetStatus.ACTIVE
                        for o in state.bets.values()
                    )
                    if not has_odds:
                        odds_amt = min(base_bet * odds_multiple, state.rules.clamp_odds(base_bet, state.point))
                        place_if_missing(BetType.ODDS, odds_amt, {"parent_id": bet.id})
    elif name == "dont_pass_odds":
        if not any(b.type == BetType.DONT_PASS and b.status == BetStatus.ACTIVE for b in state.bets.values()):
            place_if_missing(BetType.DONT_PASS, base_bet, {})
        if state.point is not None:
            for bet in state.bets.values():
                if bet.type == BetType.DONT_PASS and bet.status == BetStatus.ACTIVE:
                    has_odds = any(
                        o.type == BetType.ODDS and o.parent_id == bet.id and o.status == BetStatus.ACTIVE
                        for o in state.bets.values()
                    )
                    if not has_odds:
                        odds_amt = min(base_bet * odds_multiple, state.rules.clamp_odds(base_bet, state.point))
                        place_if_missing(BetType.ODDS, odds_amt, {"parent_id": bet.id})
    elif name == "place_6_8":
        for number in (6, 8):
            if not any(
                b.type == BetType.PLACE and b.number == number and b.status == BetStatus.ACTIVE
                for b in state.bets.values()
            ):
                place_if_missing(BetType.PLACE, base_bet, {"number": number})
    elif name == "iron_cross":
        for number in (5, 6, 8):
            if not any(
                b.type == BetType.PLACE and b.number == number and b.status == BetStatus.ACTIVE
                for b in state.bets.values()
            ):
                place_if_missing(BetType.PLACE, base_bet, {"number": number})
        place_if_missing(BetType.FIELD, base_bet, {})
    elif name == "field_only":
        place_if_missing(BetType.FIELD, base_bet, {})


def simulate(strategy: Dict, bankroll: float, rolls: int, seed: Optional[int], rules: RulesConfig) -> SimulationResult:
    state = GameState(bankroll=bankroll, rules=rules, seed=seed)
    bankroll_series: List[float] = []
    profit_series: List[float] = []
    wagered: List[float] = []
    profit_samples: List[float] = []

    for _ in range(rolls):
        apply_strategy(state, strategy, wagered)
        before = state.bankroll
        state.roll()
        after = state.bankroll
        bankroll_series.append(after)
        profit = after - before
        profit_series.append(profit)
        profit_samples.append(profit)

    total_wagered = sum(wagered) if wagered else 0.0
    net_profit = state.bankroll - bankroll
    roi = net_profit / total_wagered if total_wagered > 0 else 0.0

    mean_profit, variance, ci_low, ci_high = estimate_house_edge_ci(profit_samples)
    avg_wager_per_roll = (total_wagered / rolls) if rolls > 0 else 0.0
    house_edge_est = -mean_profit / avg_wager_per_roll if avg_wager_per_roll > 0 else 0.0
    ci = (
        -ci_high / avg_wager_per_roll if avg_wager_per_roll > 0 else 0.0,
        -ci_low / avg_wager_per_roll if avg_wager_per_roll > 0 else 0.0,
    )

    return SimulationResult(
        bankroll_series=bankroll_series,
        profit_series=profit_series,
        total_wagered=total_wagered,
        net_profit=net_profit,
        roi=roi,
        house_edge_estimate=house_edge_est,
        house_edge_ci=ci,
        variance=variance,
        stdev=math.sqrt(variance),
    )


def canonical_house_edge_table(rules: RulesConfig) -> List[Dict]:
    pass_ev, pass_var, pass_sd, pass_edge = pass_line_stats()
    dont_ev, dont_var, dont_sd, dont_edge = dont_pass_stats()
    pass_odds_ev, pass_odds_var, pass_odds_sd, pass_odds_edge, pass_avg = pass_with_odds_stats(rules)
    dont_odds_ev, dont_odds_var, dont_odds_sd, dont_odds_edge, dont_avg = dont_pass_with_odds_stats(rules)
    field_ev, field_var, field_sd, field_edge = field_stats(rules.field_payout_2, rules.field_payout_12)

    rows = [
        {
            "bet_type": "pass_line",
            "ev": pass_ev,
            "variance": pass_var,
            "stdev": pass_sd,
            "house_edge": pass_edge,
            "notes": "Standard Pass Line",
        },
        {
            "bet_type": "dont_pass",
            "ev": dont_ev,
            "variance": dont_var,
            "stdev": dont_sd,
            "house_edge": dont_edge,
            "notes": "Don't Pass (12 pushes)",
        },
        {
            "bet_type": "pass_odds",
            "ev": pass_odds_ev,
            "variance": pass_odds_var,
            "stdev": pass_odds_sd,
            "house_edge": pass_odds_edge,
            "notes": f"Pass + odds (avg wager {pass_avg:.2f}x base)",
        },
        {
            "bet_type": "dont_pass_odds",
            "ev": dont_odds_ev,
            "variance": dont_odds_var,
            "stdev": dont_odds_sd,
            "house_edge": dont_odds_edge,
            "notes": f"Don't Pass + odds (avg wager {dont_avg:.2f}x base)",
        },
        {
            "bet_type": "field",
            "ev": field_ev,
            "variance": field_var,
            "stdev": field_sd,
            "house_edge": field_edge,
            "notes": "Field bet (configurable 2/12 payouts)",
        },
    ]

    for number in POINT_NUMBERS:
        ev, var, sd, edge = place_bet_stats(number)
        rows.append(
            {
                "bet_type": f"place_{number}",
                "ev": ev,
                "variance": var,
                "stdev": sd,
                "house_edge": edge,
                "notes": f"Place {number}",
            }
        )

    for number in (4, 6, 8, 10):
        ev, var, sd, edge = hardway_stats(number)
        rows.append(
            {
                "bet_type": f"hard_{number}",
                "ev": ev,
                "variance": var,
                "stdev": sd,
                "house_edge": edge,
                "notes": f"Hard {number}",
            }
        )

    return rows


def heatmap_data(bet_type: str, metric: str, x_values: List, y_values: List, rules: RulesConfig) -> Dict:
    matrix = []
    for y in y_values:
        row = []
        for x in x_values:
            if bet_type == "pass_odds":
                _, var, _, edge, _ = pass_with_odds_stats(rules, odds_multiple=float(x))
                value = edge if metric == "house_edge" else var
            elif bet_type == "place":
                ev, var, _, edge = place_bet_stats(int(x))
                value = edge if metric == "house_edge" else (ev if metric == "ev" else var)
            elif bet_type == "field":
                ev, var, _, edge = field_stats(int(x), int(y))
                value = edge if metric == "house_edge" else (ev if metric == "ev" else var)
            else:
                value = 0.0
            row.append(value)
        matrix.append(row)
    return {"x_values": x_values, "y_values": y_values, "matrix": matrix}
