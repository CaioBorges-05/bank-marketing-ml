"""API de propensão de conversão em telemarketing bancário."""
import json
from pathlib import Path
from typing import Literal

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, ConfigDict, Field, model_validator

PASTA = Path(__file__).resolve().parents[1] / "modelos"
PIPELINE = joblib.load(PASTA / "modelo.joblib")["pipeline"]
FAIXAS = json.loads((PASTA / "faixas.json").read_text())
CATEGORICAS = ["job", "marital", "education", "contact", "poutcome", "recencia_contato"]
NOMES = {"age": "idade", "balance": "saldo", "default": "inadimplência", "housing": "financiamento imobiliário",
         "loan": "empréstimo pessoal", "previous": "contatos anteriores", "job": "ocupação",
         "marital": "estado civil", "education": "escolaridade", "contact": "meio de contato",
         "poutcome": "resultado da campanha anterior", "recencia_contato": "tempo desde o último contato"}

EXEMPLO = {"age": 68, "job": "retired", "marital": "married", "education": "secondary", "default": 0,
           "balance": 2500, "housing": 0, "loan": 0, "contact": "cellular", "previous": 2,
           "poutcome": "success", "recencia_contato": "91_a_180d"}


class Cliente(BaseModel):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"example": EXEMPLO})

    age: int = Field(ge=18, le=100, description="Idade")
    job: Literal["admin.", "blue-collar", "entrepreneur", "housemaid", "management", "retired",
                 "self-employed", "services", "student", "technician", "unemployed", "unknown"]
    marital: Literal["divorced", "married", "single"]
    education: Literal["primary", "secondary", "tertiary", "unknown"]
    default: Literal[0, 1] = Field(description="Tem crédito em inadimplência?")
    balance: float = Field(allow_inf_nan=False, description="Saldo médio anual, em euros")
    housing: Literal[0, 1] = Field(description="Tem financiamento imobiliário?")
    loan: Literal[0, 1] = Field(description="Tem empréstimo pessoal?")
    contact: Literal["cellular", "telephone", "unknown"]
    previous: int = Field(ge=0, description="Contatos em campanhas anteriores")
    poutcome: Literal["success", "failure", "other", "sem_historico"]
    recencia_contato: Literal["nunca", "ate_90d", "91_a_180d", "181_a_365d", "mais_365d"]

    @model_validator(mode="after")
    def historico_coerente(self):
        sinais = {self.poutcome == "sem_historico", self.recencia_contato == "nunca", self.previous == 0}
        if len(sinais) > 1:
            raise ValueError("Histórico incoerente: quem nunca foi contatado deve ter poutcome='sem_historico', "
                             "recencia_contato='nunca' e previous=0. Os demais não podem usar esses valores.")
        return self


class Lista(BaseModel):
    clientes: list[Cliente] = Field(min_length=1, max_length=1000)


class Previsao(BaseModel):
    posicao: int = Field(description="Ordem sugerida de ligação (1 = primeiro)")
    indice: int = Field(description="Posição do cliente na lista enviada, a partir de 0")
    probabilidade: float
    prioridade: Literal["alta", "media", "baixa"]
    principais_fatores: list[str]


def mostrar(variavel, valor):
    if variavel in ("default", "housing", "loan"):
        return "sim" if valor else "não"
    return f"{valor:g}" if isinstance(valor, (int, float, np.number)) else valor


def explicar(entrada):
    """Três variáveis que mais mudaram cada previsão (contribuições SHAP do LightGBM)."""
    x = PIPELINE["preparo"].transform(entrada)
    contrib = PIPELINE["modelo"].predict_proba(x, pred_contrib=True)[:, :-1]
    origem = [next((c for c in CATEGORICAS if col.startswith(c + "_")), col) for col in x.columns]
    soma = pd.DataFrame(np.asarray(contrib), columns=origem).T.groupby(level=0).sum().T
    return [[f"{NOMES[v]} ({mostrar(v, entrada.iloc[i][v])}) {'aumenta' if linha[v] > 0 else 'reduz'} a chance"
             for v in linha.abs().sort_values(ascending=False).index[:3]]
            for i, linha in soma.iterrows()]


def prever(clientes):
    entrada = pd.DataFrame([c.model_dump() for c in clientes])
    prob = PIPELINE.predict_proba(entrada)[:, 1]
    fatores = explicar(entrada)
    return [Previsao(posicao=pos, indice=int(i), probabilidade=round(float(prob[i]), 4),
                     prioridade="alta" if prob[i] >= FAIXAS["alta"] else "media" if prob[i] >= FAIXAS["media"] else "baixa",
                     principais_fatores=fatores[i])
            for pos, i in enumerate(np.argsort(-prob, kind="stable"), start=1)]


app = FastAPI(
    title="Propensão de conversão em telemarketing",
    version="1.0.0",
    description="Ordena clientes pela chance de assinar um depósito a prazo. "
                "**Use para definir a ordem das ligações, não para excluir clientes.** "
                "Modelo de estudo, treinado com dados públicos de 2008 a 2010.",
)


@app.get("/", include_in_schema=False)
def inicio():
    return RedirectResponse("/docs")


@app.get("/saude", summary="Verifica se a API está no ar")
def saude():
    return {"status": "ok"}


@app.post("/prever", response_model=Previsao, summary="Prevê a chance de um cliente")
def prever_cliente(cliente: Cliente):
    return prever([cliente])[0]


@app.post("/priorizar", response_model=list[Previsao], summary="Ordena uma lista de até 1.000 clientes")
def priorizar(lista: Lista):
    return prever(lista.clientes)
