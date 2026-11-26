import pytest

from lol_metrics.config import FEATURES, ROLE_WEIGHTS, check_weights


def test_role_weights_are_valid():
    check_weights()


def test_every_role_uses_every_feature():
    for role, w in ROLE_WEIGHTS.items():
        assert list(w) == FEATURES, role


def test_check_weights_rejects_bad_sum():
    bad = {r: dict(w) for r, w in ROLE_WEIGHTS.items()}
    bad["mid"]["win"] += 0.05
    with pytest.raises(ValueError, match="mid"):
        check_weights(bad)
