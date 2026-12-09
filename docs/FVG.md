# Fair Value Gap (FVG) — configuração "vencedora" de um estudo externo

Origem: material enviado pelo usuário ("Melhor Configuração para Fair Value Gap"), que afirma,
a partir de 96 variações e 10 anos de dados, que FVG em **1H, gap ≥ 0,5 ATR, filtro
desconto/prêmio (Fibonacci da última pernada), só o primeiro reteste, entrada no fechamento
do candle que toca e respeita, SL além da borda oposta e TP 1:3** é lucrativo em todos os
ativos, e que o filtro de tendência piora.

Script: [`scripts/study_fvg.py`](../scripts/study_fvg.py). Saídas:
[`results/study_fvg.txt`](../results/study_fvg.txt),
[`results/study_fvg_grid.csv`](../results/study_fvg_grid.csv) e
`results/study_fvg_<ativo>_trades.csv` (config vencedora).

## Veredito

**Reprovada.** A configuração vencedora perde em 4 dos 5 ativos depois do custo da Lighter
e não bate o controle aleatório em nenhum (|t| < 1,1). O único positivo (WTI, +0,02 R)
tem o 1º terço negativo e vira negativo com spread 2×. A afirmação central do estudo
(1H positivo em todos os ativos) não se reproduz.

| Ativo | Trades | Acerto | R bruto | R líquido | PF | R spread 2× | t vs controle | CAGR (1% risco) | DD (1% risco) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| XAU | 577 | 23% | −0,067 | −0,179 | 0,79 | −0,257 | −1,07 | −11,6% | −72% |
| US100 | 734 | 26% | +0,032 | −0,057 | 0,93 | −0,153 | +0,04 | −5,4% | −66% |
| WTI | 846 | 27% | +0,059 | +0,022 | 1,03 | −0,027 | +0,76 | +0,5% | −40% |
| BTC | 549 | 25% | −0,017 | −0,033 | 0,96 | −0,051 | −0,16 | −3,8% | −55% |
| ETH | 637 | 23% | −0,069 | −0,078 | 0,90 | −0,088 | −1,12 | −8,3% | −55% |

Com RR 1:3 o empate exige 25% de acerto; o acerto real fica entre 23% e 27%, ou seja,
em cima do aleatório. O custo pesa: o risco mediano é de 27 bp no ouro e 37 bp no US100,
então 2 pernas de spread + funding comem 0,05–0,11 R por trade.

## Variações (240 células: 5 ativos × 15m/1H/4H × gap 0/0,5 ATR × Fib on/off × tendência on/off × RR 2/3)

- **67 de 240** células têm R líquido positivo. Só 2 têm t > 2, e as duas são do US100 15m
  com R ≈ −1 (a estratégia perde um pouco menos que o controle, que também perde tudo no custo).
- **Timeframe:** R mediano −0,094 (15m), −0,039 (1H), +0,019 (4H). Ao contrário do estudo,
  1H não é o melhor; 15m é destruído pelo custo (risco de 10–30 bp).
- **Gap ≥ 0,5 ATR:** melhora 77% dos pares comparáveis — o único achado do estudo que se confirma.
- **Fibonacci:** melhora só 33% dos pares (o estudo dizia 60%). Piora na mediana.
- **Tendência (EMA200):** melhora 59% dos pares (o estudo dizia que piora).
- **RR 3 vs 2:** RR 3 melhor em 62% dos pares, diferença pequena.
- **Melhor célula:** BTC 4H, gap 0,5, Fib, sem tendência, RR 3 — 181 trades, +0,24 R,
  terços +0,12/+0,20/+0,39, mas t = 1,35 contra o controle e escolhida a posteriori entre
  240 células. Não basta para aprovar; no máximo uma nota para quem quiser reexaminar FVG em 4H.

## Implementação

- FVG de alta no candle i: `low[i] > high[i−2]`, zona `[high[i−2], low[i]]`; baixa simétrica.
- Gap ≥ k × ATR(14, RMA) do próprio timeframe.
- "Última pernada" = máximo/mínimo das últimas 50 barras até o FVG; compra só se o meio do
  FVG está abaixo de 50% desse range, venda só se acima.
- Tendência (variação): compra só com close > EMA200, venda só com close < EMA200.
- Primeiro toque apenas; se o candle do toque fecha além da borda oposta, o FVG é descartado.
  Zona expira em 200 barras.
- Entrada na abertura da barra seguinte ao fechamento do toque (convenção do repo).
- SL 0,1 ATR além da borda oposta ("logo além"; sem folga o risco chega a ~0 em gaps de
  abertura e o R explode). TP = RR × risco. Stop/alvo resolvidos no M1, stop primeiro em
  empate, gap de abertura sai na abertura.
- Uma posição por vez por ativo. WTI ignora entradas com preço ≤ 1 (abril/2020).
- Custo: spread/perna e funding da Lighter (`CUSTO`/`FUND`). Métrica em R líquido.
- Controle: para cada trade, 20 entradas em barras aleatórias com o mesmo lado, o mesmo
  risco % e o mesmo RR. t = diferença das médias sobre o erro combinado.
