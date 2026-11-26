"""Orquestra as etapas 1-7 e devolve todas as tabelas, sem gravar nada em disco."""
from dataclasses import dataclass

import pandas as pd

from .bayes import bayes_table
from .champions import champion_difficulty, champion_tables
from .config import FEATURES, MIN_GAMES_REF, SCORE_SD
from .data import load
from .features import build_features
from .performance import league_adjust, performance
from .validation import validate


@dataclass
class ScoreResult:
    games: pd.DataFrame               # uma linha por jogador x jogo, com todas as colunas intermediarias
    players: pd.DataFrame             # score final por jogador (jogadores_score.csv)
    champions: pd.DataFrame           # dificuldade por campeao x rota
    champions_by_patch: pd.DataFrame  # dificuldade por campeao x rota x patch
    league_offsets: pd.Series         # offset de forca de cada liga, em desvios padrao
    sigma_w2: float                   # ruido jogo-a-jogo
    sigma_b2: float                   # variancia da habilidade real
    k: float                          # pseudo-jogos do prior
    validation: dict


def player_scores(d, players):
    """7. SCORE FINAL: escala 0-100 (50 = jogador medio) + metadados e componentes."""
    p, msw, sb2, k = bayes_table(d)

    ref = p[p.games >= MIN_GAMES_REF].theta
    p["score"] = (50 + SCORE_SD * (p.theta - ref.mean()) / ref.std()).clip(0, 100)
    p["score_conservador"] = (50 + SCORE_SD * (p.theta - 1.0 * p.sd_post - ref.mean()) / ref.std()).clip(0, 100)

    nick = players.drop_duplicates("id").set_index("id").nick
    last = d.sort_values("date").groupby("player_key").agg(
        time=("team_code", "last"), liga=("home_league", "first"), nome_jogo=("name", "last"))
    comp = d.groupby("player_key").agg(
        win_rate=("win", "mean"), kda=("kills", "sum"), mult_medio=("champ_mult", "mean"))
    ka = d.groupby("player_key")[["kills", "assists", "deaths"]].sum()
    comp["kda"] = (ka.kills + ka.assists) / ka.deaths.clip(lower=1)
    zc = d.groupby("player_key")[["z_" + f for f in FEATURES]].mean().round(2)
    p = p.join(last).join(comp[["win_rate", "kda", "mult_medio"]]).join(zc)
    p.insert(0, "nick", [nick.get(i, n) for i, n in zip(p.index, p.nome_jogo, strict=True)])
    p = p.drop(columns="nome_jogo")
    p["rank_geral"] = p.score.rank(ascending=False, method="min").astype(int)
    p["rank_rota"] = p.groupby("role").score.rank(ascending=False, method="min").astype(int)
    p["amostra_baixa"] = p.games < MIN_GAMES_REF
    p = p.sort_values("score", ascending=False).reset_index().rename(columns={"player_key": "player_id"})
    return p, msw, sb2, k


def run(data_dir):
    pj, players = load(data_dir)
    d = build_features(pj)
    d["player_key"] = d.player_id
    d = performance(d)
    d, off = league_adjust(d, players)
    d = champion_difficulty(d)

    p, msw, sb2, k = player_scores(d, players)
    c, cp = champion_tables(d)
    v = validate(d)
    return ScoreResult(games=d, players=p, champions=c, champions_by_patch=cp, league_offsets=off,
                       sigma_w2=msw, sigma_b2=sb2, k=k, validation=v)
