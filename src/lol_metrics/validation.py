"""VALIDACAO: confiabilidade split-half e previsao fora da amostra."""
import numpy as np

from .bayes import bayes_table


def validate(d):
    d = d.sort_values(["date", "game_id"])
    out = {}
    # (a) confiabilidade split-half (jogos pares x impares de cada jogador)
    d = d.assign(idx=d.groupby("player_key").cumcount())
    h = d.groupby(["player_key", d.idx % 2]).P_adj.mean().unstack().dropna()
    r = h.corr().iloc[0, 1]
    out["split_half_r"] = r
    out["spearman_brown"] = 2 * r / (1 + r)
    # (b) previsao fora da amostra: treina nos 70% primeiros jogos (por data), testa nos 30% finais
    cut = d.date.quantile(0.7, interpolation="nearest")
    tr, te = d[d.date <= cut], d[d.date > cut]
    p_tr, *_ = bayes_table(tr)
    tt = te.groupby("player_key").P_adj.agg(["mean", "size"])
    j = p_tr.join(tt, how="inner")
    j = j[(j.games >= 5) & (j["size"] >= 5)]
    w = j["size"]

    def rmse(pred):
        return np.sqrt((w * (j["mean"] - pred) ** 2).sum() / w.sum())

    out["n_players_teste"] = len(j)
    out["rmse_media_bruta"] = rmse(j.media_bruta)
    out["rmse_bayes"] = rmse(j.theta)
    out["rmse_so_prior"] = rmse(j.prior)
    return out
