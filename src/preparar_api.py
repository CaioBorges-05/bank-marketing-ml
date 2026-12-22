"""Gera as faixas de prioridade usadas pela API, a partir do treino.

Uso, na raiz do projeto:
    python src/preparar_api.py
"""
import json

import joblib
import numpy as np

import modelagem as md

df = md.carregar()
treino, _ = md.dividir(df)["aleatório"]
modelo = joblib.load(md.RAIZ / "modelos" / "modelo.joblib")["pipeline"]
prob = modelo.predict_proba(df.loc[treino, md.NUMERICAS + md.CATEGORICAS])[:, 1]

# Alta = 30% melhores do treino. Média = 30% seguintes. Baixa = demais.
faixas = {"alta": round(float(np.quantile(prob, 0.70)), 4),
          "media": round(float(np.quantile(prob, 0.40)), 4)}
(md.RAIZ / "modelos" / "faixas.json").write_text(json.dumps(faixas, indent=2))
print(faixas)
