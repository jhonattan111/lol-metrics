"""6. MEDIA BAYESIANA: media dos jogos encolhida para a media da rota; k estimado dos dados."""
import numpy as np


def variance_components(d, col="P_adj"):
    """ANOVA de um fator com efeitos aleatorios: sigma_w^2 (ruido jogo-a-jogo) e sigma_b^2 (habilidade real)."""
    s = d.groupby("player_key")[col].agg(["count", "mean", "var"]).dropna()
    N, J = s["count"].sum(), len(s)
    grand = (s["count"] * s["mean"]).sum() / N
    ssb = (s["count"] * (s["mean"] - grand) ** 2).sum()
    ssw = ((s["count"] - 1) * s["var"]).sum()
    msw = ssw / (N - J)
    n0 = (N - (s["count"] ** 2).sum() / N) / (J - 1)
    sb2 = max((ssb / (J - 1) - msw) / n0, 1e-6)
    return msw, sb2


def bayes_table(d, col="P_adj", k=None):
    msw, sb2 = variance_components(d, col)
    k = msw / sb2 if k is None else k
    # prior = media da rota (sem o efeito de liga) + offset de liga medio do proprio jogador
    mu_role = (d[col] - d.league_offset).groupby(d.role).mean()
    p = d.groupby("player_key").agg(
        games=(col, "size"), media_bruta=(col, "mean"), role=("role", lambda s: s.mode().iat[0]),
        liga_offset=("league_offset", "mean"))
    p["prior"] = p.role.map(mu_role) + p.liga_offset
    p["theta"] = (p.games * p.media_bruta + k * p.prior) / (p.games + k)
    p["sd_post"] = np.sqrt(msw / (p.games + k))
    return p, msw, sb2, k
