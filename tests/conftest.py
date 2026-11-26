from pathlib import Path

import pytest

DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


@pytest.fixture(scope="session")
def data_dir():
    if not any(DATA_DIR.glob("*competitivo_jogadores_jogos.csv")):
        pytest.skip(f"CSVs nao encontrados em {DATA_DIR}")
    return DATA_DIR
