import math

from app.engine.bets import hardway_payout, odds_payout, place_payout


def test_place_payouts():
    assert math.isclose(place_payout(6.0, 6), 7.0, rel_tol=1e-6)
    assert math.isclose(place_payout(5.0, 4), 9.0, rel_tol=1e-6)


def test_hardway_payouts():
    assert math.isclose(hardway_payout(1.0, 4), 7.0, rel_tol=1e-6)
    assert math.isclose(hardway_payout(1.0, 6), 9.0, rel_tol=1e-6)


def test_odds_payouts():
    assert math.isclose(odds_payout(10.0, 4, False), 20.0, rel_tol=1e-6)
    assert math.isclose(odds_payout(10.0, 4, True), 5.0, rel_tol=1e-6)
