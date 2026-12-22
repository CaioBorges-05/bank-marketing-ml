# Propensão de conversão em campanha de telemarketing bancário

> Projeto final do MBA TripleTen. Status: Entrega 1 (diagnóstico e preparação).

## Problema de negócio
Um banco vende depósitos a prazo por telefone. No período analisado, foram cerca de 24 contatos para cada venda.

- **Quem decide:** o gestor de marketing, que define a ordem da lista de ligações.
- **Decisão:** para quem ligar primeiro, com uma equipe de capacidade limitada.
- **Custo do erro:** ligar para quem não compra gasta tempo da equipe. Deixar de ligar para quem compraria perde uma venda, um erro que pode custar bem mais.

O projeto cria um modelo que ordena os clientes pela chance de conversão.

## Variável alvo
`y`: o cliente assinou o depósito a prazo (yes/no). Na base consolidada, chama-se `converteu` (1/0). A taxa de conversão é de 11,7%.

## KPIs
| Tipo | Métrica | Meta |
|---|---|---|
| Técnica | AUC-ROC (teste aleatório) | 0,80 ou mais |
| Técnica | F1-score (teste aleatório) | 0,50 ou mais |
| Robustez | AUC no período mais recente | Reportar, sem meta |
| Negócio (teste aleatório) | Vendas captadas ligando para 30% dos clientes | 70% ou mais |
| Negócio | Resultado em R$ de priorizar a lista | Definir após as premissas de custo e margem |

## Exploração inicial
- **O tempo muda tudo.** A conversão trimestral vai de 4% (2T08) a 55% (2T10), enquanto o volume de clientes contatados cai.
- **`duration` é leakage.** Só é conhecida depois da ligação e foi removida.
- **Histórico pesa.** Quem comprou na campanha anterior converte 65%, contra 9% de quem nunca foi contatado.
- **Teste de hipótese.** O efeito do histórico é significativo (p < 0,001) mesmo comparando clientes do mesmo trimestre. A razão de chances cai de 18,2 para 3,7 com esse controle.
- **Idade tem relação em U.** Até 24 anos e 65+ convertem mais, embora a correlação seja quase zero.
- **Cortar a lista pode dar prejuízo.** No período recente, ligar só para 30% dos clientes compensa apenas se a margem por venda for menor que cerca de 9 contatos. Priorizar é o uso mais seguro do modelo (`notebooks/02_previa_impacto.ipynb`).

Detalhes em `notebooks/01_eda_preparacao.ipynb`.

## Base de dados
- Original: `dados/bank-full.csv` (45.211 linhas)
- Consolidada: `dados/base_consolidada.csv` (45.195 linhas, 15 colunas)
- Dicionário das duas: `dados/dicionario.txt`

## Estrutura
- `dados/`: bases e dicionário
- `src/`: script de consolidação e cálculo de impacto
- `notebooks/`: análises, em ordem numérica
- `Relatorios/`: validações e relatórios de revisão

## Como rodar
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/consolidar_base.py   # gera a base consolidada
jupyter notebook
```

## Fonte
S. Moro, R. Laureano e P. Cortez. Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology. ESM'2011, pp. 117-121. Base: https://archive.ics.uci.edu/dataset/222/bank+marketing
