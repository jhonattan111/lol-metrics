"""2. FEATURES: taxas por minuto, share de gold do time, diferencas vs. oponente da mesma rota."""


def build_features(pj):
    d = pj.copy()
    d["minutes"] = d.duration / 60.0
    d["cspm"] = d.cs / d.minutes
    d["kills_pm"] = d.kills / d.minutes
    d["assists_pm"] = d.assists / d.minutes
    d["deaths_pm"] = d.deaths / d.minutes
    d["ward_p"] = d.wards_placed / d.minutes
    d["ward_d"] = d.wards_destroyed / d.minutes
    d["kp"] = d.kill_participation.clip(0, 1)
    d["dmg_share"] = d.damage_share
    d["win"] = d.win.astype(float)

    team_gold = d.groupby(["game_id", "side"]).gold.transform("sum")
    d["gold_share"] = d.gold / team_gold

    # diferenca contra o oponente direto (mesma rota, outro lado)
    opp = d[["game_id", "role", "side", "cs", "gold"]].copy()
    opp["side"] = opp.side.map({"blue": "red", "red": "blue"})
    opp = opp.rename(columns={"cs": "opp_cs", "gold": "opp_gold"})
    d = d.merge(opp, on=["game_id", "role", "side"], how="left", validate="1:1")
    d["cs_diff"] = (d.cs - d.opp_cs) / d.minutes
    d["gold_diff"] = (d.gold - d.opp_gold) / d.minutes
    return d
