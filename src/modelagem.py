"""Funções compartilhadas pelos notebooks de modelagem."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.metrics import (accuracy_score, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parents[1]
SEMENTE = 42
ALVO = "converteu"
NUMERICAS = ["age", "balance", "default", "housing", "loan", "previous"]
CATEGORICAS = ["job", "marital", "education", "contact", "poutcome", "recencia_contato"]


def carregar():
    return pd.read_csv(RAIZ / "dados" / "base_consolidada.csv", parse_dates=["data_contato"])


def dividir(df):
    """Dois testes: aleatório (20%) e período recente (últimos 20% das linhas)."""
    aleatorio = train_test_split(df.index, test_size=0.2, random_state=SEMENTE, stratify=df[ALVO])
    corte = int(0.8 * len(df))
    return {"aleatório": tuple(aleatorio), "recente": (df.index[:corte], df.index[corte:])}


def criar_pipeline(modelo, numericas=NUMERICAS, categoricas=CATEGORICAS):
    """Escala e codificação ficam no pipeline para serem ajustadas só no treino."""
    preparo = ColumnTransformer([
        ("num", StandardScaler(), list(numericas)),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), list(categoricas)),
    ], verbose_feature_names_out=False)
    preparo.set_output(transform="pandas")
    return Pipeline([("preparo", preparo), ("modelo", modelo)])


def melhor_corte(pipeline, X, y):
    """Escolhe o corte de maior F1 com previsões fora da amostra, só no treino."""
    cv = StratifiedKFold(5, shuffle=True, random_state=SEMENTE)
    prob = cross_val_predict(pipeline, X, y, cv=cv, method="predict_proba")[:, 1]
    cortes = np.arange(0.05, 0.90, 0.01)
    return float(max(cortes, key=lambda c: f1_score(y, prob >= c)))


def captacao(y, prob, fracao=0.30):
    """Parcela das vendas que está nos clientes mais bem ranqueados."""
    y, prob = np.asarray(y), np.asarray(prob)
    topo = np.argsort(-prob, kind="stable")[:int(fracao * len(prob))]
    return y[topo].sum() / y.sum()


def metricas(y, prob, corte):
    prev = np.asarray(prob) >= corte
    return {"acurácia": accuracy_score(y, prev), "precisão": precision_score(y, prev, zero_division=0),
            "recall": recall_score(y, prev), "F1": f1_score(y, prev),
            "AUC": roc_auc_score(y, prob), "vendas no top 30%": captacao(y, prob)}
