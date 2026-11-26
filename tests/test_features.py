import pandas as pd
import pytest

from lol_metrics.features import build_features


@pytest.fixture
def one_game():
    """Um jogo de 20 min com so duas rotas por lado (suficiente para as features)."""
    base = dict(game_id="g1", duration=1200, kills=2, deaths=1, assists=3, wards_placed=10,
                wards_destroyed=4, kill_participation=0.5, damage_share=0.25)
    rows = [
        dict(base, side="blue", role="top", cs=200, gold=10000, win=True),
        dict(base, side="blue", role="mid", cs=240, gold=12000, win=True),
        dict(base, side="red", role="top", cs=180, gold=9000, win=False),
        dict(base, side="red", role="mid", cs=260, gold=11000, win=False),
    ]
    return pd.DataFrame(rows)


def test_per_minute_rates(one_game):
    d = build_features(one_game)
    assert d.loc[0, "cspm"] == pytest.approx(200 / 20)
    assert d.loc[0, "deaths_pm"] == pytest.approx(1 / 20)


def test_gold_share_sums_to_one_per_team(one_game):
    d = build_features(one_game)
    assert d.groupby("side").gold_share.sum().tolist() == pytest.approx([1.0, 1.0])


def test_diffs_against_lane_opponent(one_game):
    d = build_features(one_game).set_index(["side", "role"])
    assert d.loc[("blue", "top"), "cs_diff"] == pytest.approx((200 - 180) / 20)
    assert d.loc[("red", "mid"), "gold_diff"] == pytest.approx((11000 - 12000) / 20)
    assert d.loc[("blue", "mid"), "cs_diff"] == pytest.approx(-d.loc[("red", "mid"), "cs_diff"])
