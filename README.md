# Propensão de conversão em campanha de telemarketing bancário

> Projeto final do MBA TripleTen. Status: Etapas 1 a 4 concluídas.

**API no ar:** https://bank-marketing-ml-bfek.onrender.com (a documentação interativa abre direto)

O plano gratuito desliga a API quando ninguém usa. A primeira chamada pode levar 1 minuto ou mais. Se demorar, espere e recarregue a página.

## Problema de negócio
Um banco vende depósitos a prazo por telefone. No período analisado, foram cerca de 24 contatos para cada venda.

- **Quem decide:** o gestor de marketing, que define a ordem da lista de ligações.
- **Decisão:** para quem ligar primeiro, com uma equipe de capacidade limitada.
- **Custo do erro:** ligar para quem não compra gasta tempo da equipe. Deixar de ligar para quem compraria perde uma venda, um erro que pode custar bem mais.

O projeto cria um modelo que ordena os clientes pela chance de conversão.

## Variável alvo
`y`: o cliente assinou o depósito a prazo (yes/no). Na base consolidada, chama-se `converteu` (1/0). A taxa de conversão é de 11,7%.

## Resultados e KPIs
Modelo: LightGBM otimizado com Optuna.

| Tipo | Métrica | Meta | Resultado |
|---|---|---|---|
| Técnica | AUC-ROC (teste aleatório) | 0,80 | 0,763 |
| Técnica | F1-score (teste aleatório) | 0,50 | 0,405 |
| Negócio | Vendas captadas em 30% da lista (teste aleatório) | 70% | 64,7% |
| Robustez | AUC no período recente | Só reportar | 0,702 |

**As metas não foram atingidas.** Elas foram calibradas com variáveis que saíram do modelo: `campaign`, que só é conhecida no fim, e o mês, que revela a época e piora a previsão no período recente.

**Recomendação:** usar o modelo para definir a ordem das ligações, não para cortar clientes. No cenário base, priorizar 30% da lista rende R$ 75 mil a mais do que uma ordem aleatória no período recente (cerca de 9 mil clientes). Cortar a lista daria prejuízo de R$ 150 mil. Os valores usam premissas de custo e margem para o Brasil, descritas no notebook 02.

**Viés:** o modelo prioriza menos os compradores de 45 a 54 anos (48%) do que os de até 24 (92%). O notebook 03 traz os testes e as medidas propostas.

## Exploração inicial
- **O tempo muda tudo.** A conversão trimestral vai de 4% (2T08) a 55% (2T10), enquanto o volume de clientes contatados cai.
- **`duration` é leakage.** Só é conhecida depois da ligação e foi removida.
- **Histórico pesa.** Quem comprou na campanha anterior converte 65%, contra 9% de quem nunca foi contatado.
- **Teste de hipótese.** O efeito do histórico é significativo (p < 0,001) mesmo comparando clientes do mesmo trimestre. A razão de chances cai de 18,2 para 3,7 com esse controle.
- **Idade tem relação em U.** Até 24 anos e 65+ convertem mais, embora a correlação seja quase zero.

Detalhes em `notebooks/01_eda_preparacao.ipynb`.

## Base de dados
- Original: `dados/bank-full.csv` (45.211 linhas)
- Consolidada: `dados/base_consolidada.csv` (45.195 linhas, 15 colunas)
- Dicionário das duas: `dados/dicionario.txt`

## Estrutura
- `dados/`: bases e dicionário
- `src/`: consolidação da base, funções de modelagem e cálculo de impacto
- `notebooks/`: validação (00), EDA (01), modelagem e impacto (02), otimização, SHAP e vieses (03)
- `modelos/`: modelo final treinado e faixas de prioridade
- `api/`, `tests/`, `exemplos/`: API em FastAPI, testes e exemplo de requisição
- `Relatorios/`: validações e relatórios de revisão

## Como rodar
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/consolidar_base.py   # gera a base consolidada
jupyter notebook
```

## API
| Rota | O que faz |
|---|---|
| `GET /saude` | Confirma que a API está no ar |
| `POST /prever` | Prevê a chance de um cliente |
| `POST /priorizar` | Ordena uma lista de até 1.000 clientes |

A documentação interativa fica em `/docs`. Cada resposta traz a probabilidade, a prioridade (alta, média ou baixa) e os três fatores que mais pesaram.

Rodar com Docker:
```bash
docker build -t bank-marketing-ml .
docker run -p 8000:8000 bank-marketing-ml
```

Exemplo de requisição, na raiz do projeto. Para testar no seu computador, troque a URL por `http://localhost:8000`:
```bash
curl -X POST https://bank-marketing-ml-bfek.onrender.com/priorizar \
  -H "Content-Type: application/json" \
  -d @exemplos/priorizar.json
```

Rodar os testes: `python -m pytest`

## Fontes das premissas em R$
- Tíquete médio do varejo tradicional, R$ 14.696 (jun/2026): [Anbima, via BP Money](https://bpmoney.com.br/mercado/pessoa-fisica-investe-r-914-trilhoes-no-1o-semestre-renda-fixa-lidera/)
- Custo mensal por posição de atendimento, R$ 9 mil a R$ 10 mil: [QuestionPro](https://www.questionpro.com/blog/pt_br/custo-operacao-cx/)
- Spread de 1% ao ano e ocupação de 50%: hipóteses do projeto

## Fonte dos dados
S. Moro, R. Laureano e P. Cortez. Using Data Mining for Bank Direct Marketing: An Application of the CRISP-DM Methodology. ESM'2011, pp. 117-121. Base: https://archive.ics.uci.edu/dataset/222/bank+marketing
