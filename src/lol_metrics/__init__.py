"""
Score de jogadores de LoL competitivo
=====================================

Pipeline (cada etapa e um modulo):

 1. Limpeza        (data.py)        -> remakes fora, ids ausentes resolvidos pelo nick
 2. Features       (features.py)    -> taxas por minuto, share de gold do time, diferencas vs. oponente da mesma rota
 3. Normalizacao   (performance.py) -> z-score dentro de (rota x liga), com winsorizacao em +-3
 4. Peso por rota  (performance.py) -> performance do jogo P = soma(peso[rota][feature] * z)
 5. Dificuldade    (champions.py)   -> forca do campeao (win rate acima do esperado pelo time, encolhida e
                                       por patch) vira um multiplicador sobre a nota do jogo
 6. Media bayesiana(bayes.py)       -> media dos jogos do jogador encolhida para a media da rota;
                                       o fator de encolhimento k e estimado dos proprios dados
 7. Score final    (pipeline.py)    -> escala 0-100 (50 = jogador medio)

Uso:
    lol-score --data data/raw --out output
    python -m lol_metrics --data data/raw --out output

    from lol_metrics import run
    res = run("data/raw")
    res.players.head()
"""
from .pipeline import ScoreResult, run

__version__ = "0.1.0"
__all__ = ["ScoreResult", "run", "__version__"]
