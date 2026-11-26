"""Linha de comando: roda o pipeline, grava os CSVs e imprime o resumo."""
import argparse
from pathlib import Path

import pandas as pd

from .config import ROLE_WEIGHTS
from .pipeline import ScoreResult, run

DEFAULT_DATA = Path("data/raw")
DEFAULT_OUT = Path("output")

CHAMP_COLS = ["champion", "role", "picks", "pick_rate", "win_rate", "expected_wr", "vantagem", "multiplicador"]
SHOW_COLS = ["nick", "role", "time", "liga", "games", "win_rate", "media_bruta", "score", "score_conservador"]


def save(res: ScoreResult, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    res.players.round(4).to_csv(out_dir / "jogadores_score.csv", index=False)
    res.champions.round(4).to_csv(out_dir / "campeoes_dificuldade.csv", index=False)
    res.champions_by_patch.round(4).to_csv(out_dir / "campeoes_dificuldade_por_patch.csv", index=False)


def report(res: ScoreResult):
    print("offsets de liga (desvios padrao):", res.league_offsets.round(2).to_dict())
    print(f"sigma_w^2={res.sigma_w2:.3f}  sigma_b^2={res.sigma_b2:.3f}  k (pseudo-jogos do prior) = {res.k:.1f}")

    print("\n== VALIDACAO ==")
    for kk, vv in res.validation.items():
        print(f"{kk}: {vv:.4f}" if isinstance(vv, float) else f"{kk}: {vv}")

    p, c, d = res.players, res.champions, res.games
    pd.set_option("display.width", 200)
    print("\n== TOP 10 GERAL (games>=10) ==")
    print(p[~p.amostra_baixa].head(10)[SHOW_COLS].round(2).to_string(index=False))
    for r in ROLE_WEIGHTS:
        print(f"\n== TOP 5 {r.upper()} (games>=10) ==")
        print(p[(p.role == r) & ~p.amostra_baixa].head(5)[SHOW_COLS].round(2).to_string(index=False))
    print("\n== Campeoes: menores/maiores multiplicadores (picks>=40) ==")
    cc = c[c.picks >= 40].sort_values("multiplicador")
    print(cc.head(6)[CHAMP_COLS].round(3).to_string(index=False))
    print(cc.tail(6)[CHAMP_COLS].round(3).to_string(index=False))
    print("\nvantagem (por pick) quantis:", d.adv.quantile([.01, .05, .5, .95, .99]).round(3).to_dict())
    print("multiplicador quantis:", d.champ_mult.quantile([.01, .05, .5, .95, .99]).round(3).to_dict())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="lol-score", description="Score de jogadores de LoL competitivo")
    ap.add_argument("--data", type=Path, default=DEFAULT_DATA, help=f"pasta com os CSVs (padrao: {DEFAULT_DATA})")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT, help=f"pasta de saida (padrao: {DEFAULT_OUT})")
    ap.add_argument("-q", "--quiet", action="store_true", help="so grava os CSVs, sem imprimir o resumo")
    a = ap.parse_args(argv)

    res = run(a.data)
    save(res, a.out)
    if not a.quiet:
        report(res)
    print(f"\narquivos gravados em {a.out.resolve()}")


if __name__ == "__main__":
    main()
