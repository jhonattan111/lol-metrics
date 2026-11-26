"""5. DIFICULDADE DO CAMPEAO: forca do campeao vira um multiplicador sobre a nota do jogo."""
import numpy as np

from .config import GAME_SCALE, K_CHAMP, K_PATCH, K_TEAM, KAPPA


def champion_difficulty(d):
    """
    vantagem do campeao = quanto o time vence ACIMA do esperado so pela forca do time.
      - tira o efeito "time forte ganha com qualquer coisa" (log5 com win rate encolhido dos times)
      - encolhe para 0 quando ha poucos picks  -> campeao raro nao ganha/perde multiplicador por sorte
      - refina por patch ("como o campeao performou na epoca")
      - leave-one-out: o proprio jogo nao entra na estatistica que o avalia
    Campeao muito pickado e com win rate alto => vantagem alta e confiavel => multiplicador < 1.
    Campeao muito pickado e com win rate baixo => multiplicador > 1.
    """
    d = d.copy()
    # identidade do time por (jogo, lado)
    tid = d.groupby(["game_id", "side"]).team_id.transform(lambda s: s.mode().iat[0])
    d["tid"] = tid
    tg = d.drop_duplicates(["game_id", "side"])[["game_id", "side", "tid", "win"]]
    ts = tg.groupby("tid").win.agg(["sum", "count"])
    ts["wr"] = (ts["sum"] + K_TEAM * 0.5) / (ts["count"] + K_TEAM)
    d["team_wr"] = d.tid.map(ts.wr)

    opp = d.drop_duplicates(["game_id", "side"])[["game_id", "side", "team_wr"]].copy()
    opp["side"] = opp.side.map({"blue": "red", "red": "blue"})
    d = d.merge(opp.rename(columns={"team_wr": "opp_wr"}), on=["game_id", "side"], how="left")
    a, b = d.team_wr, d.opp_wr.fillna(0.5)
    d["p_exp"] = a * (1 - b) / (a * (1 - b) + b * (1 - a))        # log5
    d["r"] = d.win - d.p_exp

    d["ckey"] = d.champion + "|" + d.role
    g = d.groupby("ckey").r
    S, N = g.transform("sum"), g.transform("count")
    e_c = (S - d.r) / (N - 1 + K_CHAMP)
    gp = d.groupby(["ckey", "patch"]).r
    Sp, Np = gp.transform("sum"), gp.transform("count")
    d["adv"] = ((Sp - d.r) + K_PATCH * e_c) / (Np - 1 + K_PATCH)
    d["champ_mult"] = np.exp(-KAPPA * d.adv)

    # nota do jogo em escala multiplicativa: G = exp(a*P) * mult  ->  em log:  a*P + ln(mult)
    d["P_adj"] = d.P + np.log(d.champ_mult) / GAME_SCALE
    d["game_rating"] = np.exp(GAME_SCALE * d.P) * d.champ_mult
    return d


def champion_tables(d):
    """Tabelas de dificuldade por (campeao, rota) e por (campeao, rota, patch)."""
    n_games = d.game_id.nunique()
    g = d.groupby(["champion", "role"])
    c = g.agg(picks=("r", "size"), win_rate=("win", "mean"), expected_wr=("p_exp", "mean"),
              resid_sum=("r", "sum"), perf_media=("P", "mean")).reset_index()
    c["pick_rate"] = c.picks / n_games
    c["vantagem"] = c.resid_sum / (c.picks + K_CHAMP)
    c["multiplicador"] = np.exp(-KAPPA * c.vantagem)
    c = c.drop(columns="resid_sum").sort_values("picks", ascending=False)

    gp = d.groupby(["champion", "role", "patch"]).agg(
        picks=("r", "size"), win_rate=("win", "mean"), resid_sum=("r", "sum")).reset_index()
    base = c.set_index(["champion", "role"]).vantagem
    gp["vantagem_champ"] = [base[(a, b)] for a, b in zip(gp.champion, gp.role, strict=True)]
    gp["vantagem_patch"] = (gp.resid_sum + K_PATCH * gp.vantagem_champ) / (gp.picks + K_PATCH)
    gp["multiplicador"] = np.exp(-KAPPA * gp.vantagem_patch)
    gp = gp.drop(columns="resid_sum")
    return c, gp
