import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))
from api.main import EXEMPLO, app  # noqa: E402

api = TestClient(app)
SEM_HISTORICO = {**EXEMPLO, "age": 48, "job": "blue-collar", "balance": 50, "housing": 1, "loan": 1,
                 "previous": 0, "poutcome": "sem_historico", "recencia_contato": "nunca"}


def test_saude():
    assert api.get("/saude").json() == {"status": "ok"}


def test_prever():
    r = api.post("/prever", json=EXEMPLO)
    assert r.status_code == 200
    assert 0 <= r.json()["probabilidade"] <= 1
    assert len(r.json()["principais_fatores"]) == 3


def test_priorizar_ordena_pela_chance():
    r = api.post("/priorizar", json={"clientes": [SEM_HISTORICO, EXEMPLO]}).json()
    assert [p["indice"] for p in r] == [1, 0]
    assert r[0]["probabilidade"] > r[1]["probabilidade"]


@pytest.mark.parametrize("mudanca", [{"age": 10}, {"job": "astronauta"}, {"previous": 0}, {"duration": 300}])
def test_entrada_invalida(mudanca):
    assert api.post("/prever", json={**EXEMPLO, **mudanca}).status_code == 422
