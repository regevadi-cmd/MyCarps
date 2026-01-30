import math

from app.engine.analytics import WAYS, pass_line_stats


def test_dice_distribution_sum():
    assert sum(WAYS.values()) == 36


def test_pass_line_house_edge_close():
    _, _, _, edge = pass_line_stats()
    assert math.isclose(edge, 0.014141, rel_tol=1e-3)
