# lol-metrics

Score de jogadores de LoL competitivo: performance por rota normalizada dentro de cada liga,
ajuste de força da liga, dificuldade do campeão e média bayesiana, numa escala 0–100 (50 = jogador médio).

## Estrutura

```
lol_metrics/
├── pyproject.toml          # metadados, dependências, entry point, config de pytest e ruff
├── requirements.txt        # dependências de execução com versões fixadas
├── requirements-dev.txt    # requirements.txt + pacote editável + pytest/ruff
├── data/
│   └── raw/                # CSVs de entrada (competitivo_*.csv)
├── output/                 # CSVs gerados (ignorado pelo git)
├── src/lol_metrics/
│   ├── config.py           # pesos por rota e todos os parâmetros do modelo
│   ├── data.py             # 1. leitura e limpeza
│   ├── features.py         # 2. features por minuto e diferenças vs. oponente
│   ├── performance.py      # 3-4. z-score por rota x liga, peso por rota, offset de liga
│   ├── champions.py        # 5. dificuldade do campeão
│   ├── bayes.py            # 6. média bayesiana
│   ├── validation.py       # split-half e previsão fora da amostra
│   ├── pipeline.py         # 7. orquestra tudo e monta o score final
│   └── cli.py              # comando `lol-score`
└── tests/
```

## Dados

Os CSVs não são versionados. Coloque em `data/raw/` os arquivos abaixo (só as colunas usadas pelo pipeline):

| arquivo | colunas usadas |
|---|---|
| `competitivo_jogadores_jogos.csv` | uma linha por jogador x jogo: `game_id`, `player_id`, `name`, `role`, `side`, `league_slug`, `patch`, `date`, `duration`, `champion`, `team_id`, `team_code`, `win`, `kills`, `deaths`, `assists`, `cs`, `gold`, `kill_participation`, `damage_share`, `wards_placed`, `wards_destroyed` |
| `competitivo_jogadores.csv` | cadastro: `id`, `nick`, `league` |
| `competitivo_times.csv` | cadastro: `code` (tag do time, usada para resolver nicks sem id) |

## Instalação (Windows / PowerShell)

```powershell
python -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
pip install -r requirements-dev.txt
```

Só para executar (sem ferramentas de dev): `pip install -r requirements.txt` e depois `pip install -e .`.

## Uso

```powershell
lol-score
```

Padrões: lê de `data/raw` e grava em `output/`. Outras opções:

```powershell
lol-score --data C:\outra\pasta --out resultados --quiet
```

Também funciona como `python -m lol_metrics`, ou direto no Python/notebook:

```python
from lol_metrics import run

res = run("data/raw")
res.players.head(20)          # score por jogador
res.champions                 # dificuldade por campeão x rota
res.validation                # métricas de validação
```

### Saídas

| arquivo | conteúdo |
|---|---|
| `jogadores_score.csv` | score, score conservador, ranks geral/por rota, componentes z médios |
| `campeoes_dificuldade.csv` | picks, win rate, vantagem e multiplicador por campeão x rota |
| `campeoes_dificuldade_por_patch.csv` | o mesmo, por patch |

## Desenvolvimento

```powershell
pytest
```

```powershell
ruff check .
```

Os parâmetros do modelo (pesos por rota, encolhimentos, escala) ficam todos em `src/lol_metrics/config.py`.

## Licença

[MIT](LICENSE)
