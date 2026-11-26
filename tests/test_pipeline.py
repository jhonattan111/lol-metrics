"""Teste de ponta a ponta com os CSVs reais em data/raw (pulado se nao existirem)."""
import pytest

from lol_metrics import run
from lol_metrics.cli import main


@pytest.fixture(scope="module")
def result(data_dir):
    return run(data_dir)


def test_scores_in_range(result):
    p = result.players
    assert p.score.between(0, 100).all()
    assert (p.score_conservador <= p.score + 1e-9).all()
    assert p.player_id.is_unique


def test_reference_players_centered_on_50(result):
    ref = result.players[~result.players.amostra_baixa]
    assert ref.score.mean() == pytest.approx(50, abs=1.0)


def test_bayes_beats_raw_mean_out_of_sample(result):
    v = result.validation
    assert v["rmse_bayes"] < v["rmse_media_bruta"]


def test_champion_multiplier_bounds(result):
    assert result.games.champ_mult.between(0.5, 1.5).all()


def test_cli_writes_outputs(data_dir, tmp_path):
    main(["--data", str(data_dir), "--out", str(tmp_path), "--quiet"])
    for name in ["jogadores_score.csv", "campeoes_dificuldade.csv", "campeoes_dificuldade_por_patch.csv"]:
        assert (tmp_path / name).stat().st_size > 0
