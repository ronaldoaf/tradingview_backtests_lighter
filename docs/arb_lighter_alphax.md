# Arbitragem Lighter x AlphaX (mesmo ativo)

Dados: candles 1h e funding das duas corretoras de 18/07 a 11/12/2026 (a AlphaX só serve 3.500 barras de 1h e ~2,4 dias de 1m), spread e custo reais da Lighter pela VPS (/metrics) e book da AlphaX ao vivo. Taxas: zero nas duas (Lighter conta padrão, AlphaX em promoção). Custo usado: 4 bps ida e volta somando as 4 execuções, com sensibilidade a 8 bps. Custo medido para US$5k por perna: Lighter ~0,7–0,8 bps, AlphaX 0,01–0,5 bps (WTI ~1,3 bps).

## 1. Basis (preço Lighter / AlphaX)
Regra: se o basis se afasta mais de k bps da mediana de 72h, vende a corretora cara e compra a barata; sai quando volta à mediana ou em 48h. Entrada no mesmo fechamento (lag 0, otimista) ou uma barra depois (lag 1). Validação em 1m nos últimos 2,4 dias, com lag de 1 a 5 min.

| Ativo | Desvio sd 1h (out–dez) | Melhor lag 1, custo 4 bps (out–dez) | 1m recente | Veredito |
|---|---|---|---|---|
| XAU | 2,6 bps | ~0 bps/trade | -2 a -3 bps | Reprovado |
| US100 | 5,4 bps (era 11–12 em jul–ago) | +4,2 bps (k10, 39 trades); zero com custo de 8 bps | -1,4 a -2,7 bps | Reprovado (edge sumiu) |
| WTI | 3,6 bps | ~0 | -1,2 a -3 bps | Reprovado |
| BTC | 1,4 bps | negativo | -2 a -4 bps | Reprovado |
| ETH | 1,3 bps | ~0 | sem dado 1m | Reprovado |

No período todo o US100 parecia ótimo (+7,9 bps por trade com lag 1, 236 trades), mas quase todo o lucro veio de julho a setembro, quando o NAS100 da AlphaX tinha volume baixíssimo e fechamentos velhos. O desvio médio caiu de 13 bps (jul/ago) para 3–4 bps (out–dez), abaixo do custo. Com lag 0 tudo parece lucrativo, mas isso é só a distância entre dois "últimos negócios" no mesmo instante, não é executável.

## 2. Carry de funding delta-neutro
Funding em % a.a. sobre o nominal, para a posição indicada:

| Ativo | Posição que recebe | Período todo | Out–dez | Por mês (out / nov / dez) |
|---|---|---|---|---|
| XAU | long Lighter / short AlphaX | 4,0% | 6,6% | 10,6 / 5,0 / -0,9 |
| US100 | long Lighter / short AlphaX | 8,0% | 5,1% | 8,0 / 5,5 / -4,5 |
| WTI | long AlphaX / short Lighter | 9,3% | 1,9% | 5,7 / -1,4 / 0,1 |
| BTC | long AlphaX / short Lighter | 2,7% | 2,8% | 3,0 / 2,9 / 2,0 |
| ETH | long AlphaX / short Lighter | 2,1% | 1,9% | 0,6 / 2,9 / 2,9 |

Com 5x em cada perna o capital é 40% do nominal, então 5% de carry vira ~12% a.a. sobre o capital. Mas o sinal virou em dezembro em XAU e US100, o basis pode andar contra, há risco de liquidar uma perna num pico e há risco de contraparte da AlphaX. BTC e ETH são estáveis, mas 2–3% a.a. no nominal não paga o risco.

**Veredito:** nenhuma das duas formas é aprovada. A única que vale acompanhar é o carry de XAU/US100 (long Lighter, short AlphaX), em observação, caso o diferencial volte a ficar acima de ~5% a.a. por várias semanas.

Scripts em `scripts/arb_lighter_alphax/`: dll.py e adl.py baixam os dados, an.py faz a grade 1h e o funding, us.py detalha os trades, dl1m.py e m1.py validam em 1m, asp.py mede o book da AlphaX.
