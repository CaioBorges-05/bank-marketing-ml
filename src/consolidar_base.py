"""Consolida a base Bank Marketing para o processo de ML.

Uso, na raiz do projeto:
    python src/consolidar_base.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ORIGEM = RAIZ / "dados" / "bank-full.csv"
DESTINO = RAIZ / "dados" / "base_consolidada.csv"

MESES = ["jan", "feb", "mar", "apr", "may", "jun",
         "jul", "aug", "sep", "oct", "nov", "dec"]
ANO_INICIAL = 2008  # a documentação da UCI informa maio/2008 a novembro/2010


def carregar(caminho=ORIGEM):
    return pd.read_csv(caminho, sep=";")


def criar_data(df):
    """Reconstrói a data. O ano não vem na base, mas as linhas são cronológicas:
    quando o mês "volta" (dezembro para janeiro), o ano avança."""
    df = df.copy()
    mes = df["month"].map({nome: i for i, nome in enumerate(MESES, start=1)})
    ano = ANO_INICIAL + (mes.diff() < 0).cumsum()
    df["data_contato"] = pd.to_datetime({"year": ano, "month": mes, "day": df["day"]})
    return df


def tratar_historico(df):
    """Dá significado ao -1 de pdays e ao unknown de poutcome."""
    df = df.copy()
    nunca = df["pdays"] == -1
    df["recencia_contato"] = pd.cut(
        df["pdays"],
        bins=[-2, -1, 90, 180, 365, float("inf")],
        labels=["nunca", "ate_90d", "91_a_180d", "181_a_365d", "mais_365d"],
    ).astype(str)
    df.loc[nunca, "poutcome"] = "sem_historico"
    # Poucos clientes têm histórico, mas sem resultado registrado
    df.loc[~nunca & (df["poutcome"] == "unknown"), "poutcome"] = "other"
    return df


def converter_binarias(df):
    df = df.copy()
    for coluna in ["default", "housing", "loan", "y"]:
        df[coluna] = df[coluna].map({"no": 0, "yes": 1})
    return df.rename(columns={"y": "converteu"})


def remover_leakage(df):
    """A duração só é conhecida depois que a ligação termina."""
    return df.drop(columns="duration")


def remover_duplicadas(df):
    """Sem duration, linhas idênticas podem ser o mesmo cliente no treino e no teste."""
    return df.drop_duplicates().reset_index(drop=True)


def remover_redundantes(df):
    """pdays virou recencia_contato; day e month viraram data_contato."""
    return df.drop(columns=["pdays", "day", "month"])


ETAPAS = [criar_data, tratar_historico, converter_binarias,
          remover_leakage, remover_duplicadas, remover_redundantes]


def consolidar(df):
    for etapa in ETAPAS:
        df = etapa(df)
    return df


if __name__ == "__main__":
    base = consolidar(carregar())
    base.to_csv(DESTINO, index=False)
    print(f"{len(base)} linhas e {base.shape[1]} colunas salvas em {DESTINO.name}")
