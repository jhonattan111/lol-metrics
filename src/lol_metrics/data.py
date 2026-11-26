"""1. LIMPEZA: leitura dos CSVs, remakes fora, ids ausentes resolvidos pelo nick."""
from pathlib import Path

import pandas as pd

from .config import FILE_PLAYER_GAMES, FILE_PLAYERS, FILE_TEAMS, MIN_DURATION


def find(data_dir, suffix):
    hits = sorted(Path(data_dir).glob(f"*{suffix}"))
    if not hits:
        raise FileNotFoundError(f"nenhum arquivo *{suffix} em {data_dir}")
    return hits[0]


def load(data_dir):
    """Retorna (linhas jogador x jogo limpas, cadastro de jogadores)."""
    pj = pd.read_csv(find(data_dir, FILE_PLAYER_GAMES), dtype={"player_id": str})
    players = pd.read_csv(find(data_dir, FILE_PLAYERS), dtype={"id": str})
    teams = pd.read_csv(find(data_dir, FILE_TEAMS), dtype={"id": str})

    pj = pj[pj.duration >= MIN_DURATION].copy()

    # Alguns registros vem sem player_id e com o nick prefixado pela tag do time (ex.: "WBGZika").
    codes = sorted(teams.code.dropna().unique(), key=len, reverse=True)
    nick2id = {n.strip().lower(): i for n, i in zip(players.nick, players.id, strict=True) if i.isdigit()}
    name2id = (pj[pj.player_id.fillna("").str.isdigit()]
               .assign(n=lambda d: d.name.str.strip().str.lower())
               .drop_duplicates("n").set_index("n").player_id.to_dict())

    def resolve(row):
        pid = row.player_id
        if isinstance(pid, str) and pid.isdigit():
            return pid
        name = str(row["name"]).strip().lower()
        cands = [name] + [name[len(c):] for c in codes if name.startswith(c.lower())]
        for c in cands:
            if c in name2id:
                return name2id[c]
            if c in nick2id:
                return nick2id[c]
        return "nome:" + cands[-1]          # sem id -> chave pelo nome

    bad = ~pj.player_id.fillna("").str.isdigit()
    pj.loc[bad, "player_id"] = pj[bad].apply(resolve, axis=1)
    return pj, players
