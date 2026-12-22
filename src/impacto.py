"""Converte o resultado do modelo em R$.

Compara duas estratégias: ligar para todos ou só para os clientes mais bem ranqueados.
"""
import numpy as np


def impacto(real, prob, contatos, custo_contato, margem_venda, fracao=0.30):
    """real: 1 se comprou. prob: chance prevista. contatos: ligações feitas ao cliente."""
    real, prob, contatos = map(np.asarray, (real, prob, contatos))
    ligar = np.zeros(len(prob), dtype=bool)
    ligar[np.argsort(-prob, kind="stable")[:int(fracao * len(prob))]] = True

    evitados = contatos[~ligar].sum()
    perdidas = real[~ligar].sum()
    return {
        "contatos_evitados": int(evitados),
        "vendas_mantidas_%": round(100 * real[ligar].sum() / real.sum(), 1),
        "vendas_perdidas": int(perdidas),
        "custo_evitado": evitados * custo_contato,
        "margem_perdida": perdidas * margem_venda,
        "ganho_liquido": evitados * custo_contato - perdidas * margem_venda,
        # Acima desta margem por venda, cortar a lista dá prejuízo
        "margem_de_equilibrio": round(evitados * custo_contato / perdidas, 2) if perdidas else float("inf"),
    }
