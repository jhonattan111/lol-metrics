"""Configuracao do modelo: todos os "botoes" do score ficam aqui."""

# Pesos por rota. Sinal negativo = quanto MENOR, melhor. A soma dos |pesos| e 1.
# Repare: suporte nao e cobrado por CS/dano; top quase nao e cobrado por dano.
ROLE_WEIGHTS = {
    #            cspm  gold_sh cs_diff gold_diff kp   dmg_sh deaths_pm kills_pm assists_pm ward_p ward_d win
    "top":     dict(cspm=.10, gold_share=.10, cs_diff=.08, gold_diff=.17, kp=.10, dmg_share=.04,
                    deaths_pm=-.15, kills_pm=.06, assists_pm=.04, ward_p=.02, ward_d=.04, win=.10),
    "jungle":  dict(cspm=.06, gold_share=.08, cs_diff=.05, gold_diff=.12, kp=.20, dmg_share=.06,
                    deaths_pm=-.13, kills_pm=.05, assists_pm=.06, ward_p=.03, ward_d=.06, win=.10),
    "mid":     dict(cspm=.10, gold_share=.10, cs_diff=.06, gold_diff=.12, kp=.11, dmg_share=.14,
                    deaths_pm=-.12, kills_pm=.06, assists_pm=.04, ward_p=.02, ward_d=.03, win=.10),
    "bottom":  dict(cspm=.12, gold_share=.10, cs_diff=.06, gold_diff=.10, kp=.10, dmg_share=.18,
                    deaths_pm=-.14, kills_pm=.06, assists_pm=.02, ward_p=.01, ward_d=.01, win=.10),
    "support": dict(cspm=.00, gold_share=.05, cs_diff=.00, gold_diff=.05, kp=.22, dmg_share=.04,
                    deaths_pm=-.18, kills_pm=.02, assists_pm=.12, ward_p=.13, ward_d=.08, win=.11),
}  # fmt: skip

FEATURES = list(next(iter(ROLE_WEIGHTS.values())).keys())

MIN_DURATION = 900     # segundos; abaixo disso e remake/ff precoce
Z_CLIP = 3.0           # winsorizacao dos z-scores

# Dificuldade do campeao
K_CHAMP = 20           # pseudo-picks do prior (campeao+rota -> 0 de vantagem)
K_PATCH = 8            # pseudo-picks do prior (campeao+rota+patch -> valor do campeao geral)
K_TEAM = 8             # pseudo-jogos para a forca do time
KAPPA = 0.8            # intensidade: multiplicador = exp(-KAPPA * vantagem)  (~ +-10% nas pontas)
GAME_SCALE = 0.30      # nota do jogo = exp(GAME_SCALE * P)  (so para interpretar o multiplicador)

# Forca da liga: jogos domesticos sao normalizados dentro da propria liga, entao um astro da
# Circuito Desafiante e um astro da LCK pareceriam iguais. Corrigimos somando um offset (em desvios
# padrao de performance) estimado de como os jogadores de cada liga se saem nos torneios
# internacionais (Worlds/MSI/First Stand). Ligas sem jogo internacional usam o valor abaixo (SUPOSICAO).
INTL = ["worlds", "msi", "first_stand"]
K_LEAGUE = 100         # pseudo-linhas de encolhimento do offset estimado
LEAGUE_OFFSET_FALLBACK = {"cd": -0.8}
LEAGUE_SLUG = {"LCK": "lck", "LPL": "lpl", "LEC": "lec", "LCS": "lcs", "CBLOL": "cblol-brazil",
               "LCP": "lcp", "Circuito Desafiante": "cd"}

MIN_GAMES_REF = 10     # quem entra na referencia da escala 0-100
SCORE_SD = 15          # desvio padrao da escala final

# Arquivos de entrada (procurados por sufixo dentro da pasta de dados)
FILE_PLAYER_GAMES = "competitivo_jogadores_jogos.csv"
FILE_PLAYERS = "competitivo_jogadores.csv"
FILE_TEAMS = "competitivo_times.csv"


def check_weights(weights=ROLE_WEIGHTS):
    """Garante que cada rota usa as mesmas features e que a soma dos |pesos| e 1."""
    for role, w in weights.items():
        if set(w) != set(FEATURES):
            raise ValueError(f"pesos de {role} nao usam as features {FEATURES}")
        if abs(sum(abs(v) for v in w.values()) - 1) >= 1e-9:
            raise ValueError(f"pesos de {role} nao somam 1")
