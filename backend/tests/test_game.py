from app.engine.bets import BetType
from app.engine.dice import DiceRoll
from app.engine.game import GameState


def test_pass_line_comeout_win():
    state = GameState(bankroll=100)
    bet = state.place_bet(BetType.PASS_LINE, 10, {})
    roll = DiceRoll(3, 4, 7, False)
    result = state._resolve_bet(bet, roll, None)
    assert result.outcome == "win"
    assert state.bankroll == 110


def test_dont_pass_push_on_12():
    state = GameState(bankroll=100)
    bet = state.place_bet(BetType.DONT_PASS, 10, {})
    roll = DiceRoll(6, 6, 12, True)
    result = state._resolve_bet(bet, roll, None)
    assert result.outcome == "push"
    assert state.bankroll == 100


def test_come_bet_sets_point():
    state = GameState(bankroll=100)
    state.point = 5
    bet = state.place_bet(BetType.COME, 10, {})
    roll = DiceRoll(3, 3, 6, True)
    result = state._resolve_bet(bet, roll, state.point)
    assert result is None
    assert bet.point == 6


def test_odds_resolution_on_point():
    state = GameState(bankroll=100)
    state.point = 6
    pass_bet = state.place_bet(BetType.PASS_LINE, 10, {})
    odds_bet = state.place_bet(BetType.ODDS, 20, {"parent_id": pass_bet.id})
    roll = DiceRoll(3, 3, 6, True)
    pass_result = state._resolve_bet(pass_bet, roll, state.point)
    odds_result = state._resolve_odds(odds_bet, roll, pass_result.outcome)
    assert pass_result.outcome == "win"
    assert odds_result.outcome == "win"


def test_place_bet_loses_on_seven():
    state = GameState(bankroll=100)
    bet = state.place_bet(BetType.PLACE, 10, {"number": 6})
    roll = DiceRoll(3, 4, 7, False)
    result = state._resolve_bet(bet, roll, 6)
    assert result.outcome == "lose"
