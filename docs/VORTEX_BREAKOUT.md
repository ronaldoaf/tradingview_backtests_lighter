# Vortex Breakout (Trader DNA, vídeo `cd1C9TuK99c`)

**Veredito: aprovada só no ouro (XAU 1h). Reprovada em US100, WTI, BTC e ETH.** No M5, o timeframe do vídeo, não sobrevive em nenhum dos 5 ativos.

Script: `scripts/study_vortex.py`. Grade: `results/vortex_grid_todos.csv` (72 combinações × 5 ativos). Robustez: `results/vortex_robustez*.csv`. Trades do XAU 1h: `results/vortex_xau_1h_trades.csv`.

## Formalização (o que o vídeo deixa em aberto)

| Item | Escolha |
| --- | --- |
| Zona de Bollinger | base = SMA20, σ = desvio populacional 20. Alta válida no fechamento: `close > base + zk·σ` **e** `VI+ > VI-` (Vortex 14). `zk` = 0,1 (acima da banda interna) ou 0,5 (acima da zona inteira). Baixa é o espelho |
| Swing | fractal com `k` barras de cada lado (k = 2 ou 3), usado só depois de confirmado (k barras depois) |
| Pullback ("recuo claro, não um candle só") | desde o último swing high confirmado houve pelo menos `P` candles de baixa (close < open), P = 2 ou 3, e o close atual está abaixo do swing high |
| Ordem | buy stop no swing high, válida na barra seguinte enquanto tendência e pullback seguem válidos no fechamento. Cada swing gera no máximo uma entrada. Preenchimento no M1 a `max(nível, abertura do minuto)` |
| SL | último swing low confirmado (estrutural) |
| Saídas | `trail`: SL + trailing de 1/3 da distância do SL com step de 1/5 (alt. 1). `rr3`: SL + alvo 3R (alt. 2). `rr3t`: SL + alvo 3R + trailing (exemplo do ouro M5) |
| Execução | stop/alvo/trailing no M1; no mesmo minuto, o stop vem primeiro, e o trailing só se move depois da checagem. Uma posição por vez, long e short |
| Custo | `CUSTO` por perna + funding `FUND` pro-rata (constantes do repositório; são mais conservadoras que o custo atual medido na VPS: XAU 0,49 bp, ETH 0,35 bp, BTC 0,08 bp, WTI 0,69 bp, US100 0,93 bp para uma ordem de US$5k) |

Período: treino até 31/12/2023, validação (OOS) a partir de 01/01/2024. Timeframes: 5m, 15m, 1h.

## Grade: quantas células são positivas

| Ativo | 5m | 15m | 1h |
| --- | --- | --- | --- |
| XAU | 4/24 treino+, 1 também OOS+ | 6/24, 6 | **23/24, 22** (mediana 3,4 bp treino, 8,7 bp OOS) |
| US100 | 4/24, 3 | 15/24, 4 | 16/24, 12 (mediana ~1 bp) |
| WTI | 0/24 | 20/24, 9 | 10/24, 1 |
| BTC | 12/24, 11 (mediana ~0 bp) | 0/24 | 12/24, 12 |
| ETH | 23/24, 21 (3,0 → 1,2 bp) | 24/24, 20 | 23/24, 23 |

## Robustez dos melhores (escolhidos pelo Sharpe do treino)

O controle aleatório entra a mercado em minutos sorteados, com os mesmos lados, as mesmas distâncias de SL e a mesma gestão de saída (20 sorteios). A conferência "Lighter 2026" roda a mesma regra nos candles de 1 minuto da própria Lighter (API pública, jan–dez/2026).

| Ativo / célula | Treino bp (Sharpe) | OOS bp (Sharpe) | Controle p95 | Custo 3× | Terços bp | Lighter 2026 | Leitura |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **XAU 1h zk0,5 k2 P2 trail** | +4,6 (0,97) | **+9,0 (1,32)** | +0,3 | +3,3 | +5,1 / +4,0 / +9,8 | **+13,6 bp, Sharpe 2,5, 286 trades** | **aprovada** |
| US100 1h zk0,5 k3 P3 rr3 | +39,6 (0,68) | −6,7 | — | — | 93 / −7 / 14 | — | morre no OOS |
| WTI 15m zk0,5 k2 P2 rr3 | +22,0 (0,77) | +13,9 (0,51) | +8,0 | +15,9 | 53 / 7 / −5 | +19 bp | long é negativo (−5,7 bp); só o short ganha, terço final negativo |
| BTC 1h zk0,1 k2 P3 rr3 | +44,7 (0,62) | +50,3 (1,11) | +42,6 | +45,1 | 101 / 47 / −2 | +68 bp, 74 trades | mal se distingue do controle; terço final negativo |
| ETH 5m zk0,1 k2 P2 rr3t | +3,4 (3,05) | +1,3 (1,51) | −0,1 | +1,1 | 1,4 / 1,5 / −0,4 | +1,2 bp; no período comum com a Binance, +0,2 | vantagem de 1–3 bp em ~4 mil trades/ano, decaindo; qualquer slippage a mais zera |
| ETH 15m zk0,1 k2 P3 rr3t | +5,8 (1,85) | +2,5 (1,05) | +0,9 | +3,1 | 7 / 3 / 3 | **−1,2 bp** | negativa em 2026 na Lighter |
| ETH 1h zk0,5 k2 P2 trail | +2,5 (0,20) | +8,5 (0,93) | +5,7 | +3,6 | 3 / 6 / 6 | +22 bp | treino fraco, não bate o controle no treino; vale observar |

## XAU 1h (zk 0,5, swing k=2, pullback P=2, saída trail)

- 1.572 trades de 2017 a 2026 (~170/ano), duração mediana de 3,3 h, 36% do tempo posicionado.
- +10,8% a.a. a 1x contra +13,4% do buy & hold. Sharpe diário ~1,0 contra 0,73 do B&H. Retorno menor em valor absoluto, mas com 36% de exposição.
- Long e short positivos (+4,8 e +7,8 bp líquidos), o que afasta a hipótese de ser só beta do ouro em alta.
- Só 2018 fechou negativo (−0,9%). Em 2025 fez +22,5% e em 2026 +27,9% (até outubro, na Dukascopy).
- O platô é largo: 22 das 24 células de 1h são positivas no treino e na validação; `trail` e `rr3t` dão praticamente o mesmo resultado, porque o alvo de 3R quase nunca é atingido antes do trailing. A saída só com 3R fixo (sem trailing) é fraca.
- Nos candles da própria Lighter (24/7), 2026 dá +13,6 bp por trade com Sharpe 2,5, contra +18,7 bp na Dukascopy no período comum.

## O que não funciona

- **M5, o timeframe do vídeo**, é negativo ou ~0 no XAU, no US100 e no WTI. O exemplo do vídeo (ouro M5, SL 300 / TP 900 pips) não se sustenta.
- "Almost never loses" vem do trailing de 1/3 do SL: ele dá 65–75% de acerto em qualquer ativo, inclusive no controle aleatório. O acerto alto vem da saída, não do sinal.

## Próximos passos

- XAU 1h é candidata a paper. Vale medir a correlação com a Trailing SL (QuantNomad), também aprovada no ouro.
- `scripts/lighter_1m.py` baixa o M1 da Lighter (último ano) para conferir candidatas no preço da própria corretora.
