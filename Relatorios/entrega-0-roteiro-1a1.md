# Entrega 0: roteiro do 1:1

Base: Bank Marketing (UCI), arquivo `bank-full.csv`

## 1. Contexto (5 min)
- **Origem:** UCI, base pública. Campanhas de telemarketing de um banco português, de maio/2008 a novembro/2010.
- **Problema:** o banco liga para muita gente que não compra. São 124.956 contatos para 5.289 conversões, cerca de 24 contatos por venda.
- **Solução:** ordenar os clientes por chance de conversão e ligar primeiro para os melhores.
- **Público:** gestor de marketing/CRM (define o corte da lista) e operação de call center (usa a lista).

## 2. Checklist

### Requisitos universais
| Item | Resultado | OK? |
|---|---|---|
| Volume | 45.211 linhas | Sim |
| Formato | CSV | Sim |
| Target | `y`, 100% preenchida | Sim |
| Dicionário | `dados/dicionario.txt` | Sim |
| Limpeza | 0 linhas duplicadas, 0 colunas vazias | Sim |

Ressalva: não há nulos, mas há "unknown": 81,7% em `poutcome`, 28,8% em `contact`, 4,1% em `education` e 0,6% em `job`. Em `poutcome`, quase sempre significa que o cliente nunca foi contatado antes.

### Classificação
| Item | Resultado | OK? |
|---|---|---|
| Balanceamento | 11,7% de "yes" (mínimo de 5%) | Sim |
| Target categórica | yes/no | Sim |
| Variância | Nenhuma coluna constante | Sim |

### Data leakage
| Item | Resultado | OK? |
|---|---|---|
| Variáveis do futuro | `duration` só existe depois da ligação | Remover |
| Coluna espelho | Nenhuma encontrada | Sim |
| Mistura de dados | Separar treino e teste antes de qualquer cálculo | Regra do projeto |
| IDs trapaceiros | Não há ID, mas a **ordem das linhas** é cronológica e a conversão sobe com ela | Não usar o índice |
| Dados repetidos | Não dá para confirmar se um cliente aparece duas vezes, pois não há ID. Sem `duration`, há 16 linhas repetidas | Discutir |
| Atraso da vida real | `campaign`, `contact`, `day` e `month` descrevem o último contato | Discutir |

## 3. O ponto mais importante: a base muda no tempo
A conversão é de 3% no primeiro décimo do arquivo e de 47% no último. O banco passou a ligar para bem menos gente, com conversão muito maior. Isso afeta a avaliação do modelo:

| Teste (modelo simples, sem ajuste) | Conversão no teste | AUC | F1 | Vendas captadas nos 30% melhores |
|---|---|---|---|---|
| Aleatório, com `duration` (inválido) | 11,7% | 0,934 | 0,641 | 94,1% |
| Aleatório, sem `duration` | 11,7% | 0,804 | 0,499 | 71,2% |
| Temporal, sem `duration` | 31,6% | 0,674 | 0,427 | 47,2% |

- Usar `duration` infla o resultado.
- O teste temporal (treina no passado, testa no período mais recente) é mais difícil e mais próximo do uso real.

## 4. KPIs propostos
**Técnicos (teste aleatório, sem `duration`)**
- AUC-ROC de 0,80 ou mais
- F1 de 0,50 ou mais
- Reportar também o teste temporal, como medida de robustez

O exemplo do enunciado (F1 acima de 0,8) não é realista aqui: nem com `duration` o modelo simples chega lá.

**Negócio**
- Captar pelo menos 70% das vendas ligando para 30% dos clientes
- Economia em R$ = contatos evitados x custo por contato - vendas perdidas x margem por venda
- Custo por contato: premissa detalhada no notebook 02
- Margem por venda: premissa detalhada no notebook 02

## 5. Perguntas para a tutoria
1. A avaliação principal deve ser aleatória ou temporal? Proposta: aleatória para comparar modelos, temporal como teste de robustez.
2. `campaign` pode entrar? O valor final só é conhecido no último contato.
3. As metas de AUC e F1 estão adequadas, já que `duration` fica de fora?
4. A base é conhecida. A análise temporal e o cálculo em R$ bastam como diferencial?
5. Posso usar premissas de mercado para custo e margem, com a fonte documentada?

## 6. Validação da tutoria
- Data: 21/12/2026
- Decisão: ok da tutoria para uso da base
- Ajustes pedidos: nenhum
- Registrado por: Caio Borges
