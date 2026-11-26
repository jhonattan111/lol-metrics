"""3 + 4. NORMALIZACAO (z-score por rota x liga) E PESO POR ROTA, mais o ajuste de forca da liga."""
import numpy as np
import pandas as pd

from .config import (
    FEATURES,
    INTL,
    K_LEAGUE,
    LEAGUE_OFFSET_FALLBACK,
    LEAGUE_SLUG,
    ROLE_WEIGHTS,
    Z_CLIP,
    check_weights,
)


def performance(d):
    check_weights()
    grp = d.groupby(["role", "league_slug"])
    z = pd.DataFrame(index=d.index)
    for f in FEATURES:
        mu = grp[f].transform("mean")
        sd = grp[f].transform("std").replace(0, np.nan)
        z[f] = ((d[f] - mu) / sd).clip(-Z_CLIP, Z_CLIP).fillna(0.0)
    d = d.copy()
    for f in FEATURES:
        d["z_" + f] = z[f]
    w = pd.DataFrame(ROLE_WEIGHTS).T.reindex(columns=FEATURES).fillna(0.0)
    W = w.loc[d.role].to_numpy()
    d["perf_raw"] = (z.to_numpy() * W).sum(axis=1)
    # re-padroniza para variancia 1 por (rota x liga): P e comparavel entre grupos
    g = d.groupby(["role", "league_slug"]).perf_raw
    d["P"] = (d.perf_raw - g.transform("mean")) / g.transform("std")
    return d


def league_adjust(d, players):
    """Soma o offset de forca da liga na performance dos jogos domesticos."""
    d = d.copy()
    dom = d[~d.league_slug.isin(INTL)]
    home = dom.groupby("player_key").league_slug.agg(lambda x: x.mode().iat[0])
    csv_home = players.set_index("id").league.map(LEAGUE_SLUG)
    d["home_league"] = d.player_key.map(home).fillna(d.player_key.map(csv_home))
    intl = d[d.league_slug.isin(INTL)].groupby("home_league").P.agg(["mean", "size"])
    off = intl["mean"] * intl["size"] / (intl["size"] + K_LEAGUE)
    off = pd.concat([off, pd.Series(LEAGUE_OFFSET_FALLBACK)])
    d["league_offset"] = d.home_league.map(off).fillna(0.0)
    d.loc[d.league_slug.isin(INTL), "league_offset"] = 0.0     # no internacional ja estao no mesmo pool
    d["P"] = d.P + d.league_offset
    return d, off
