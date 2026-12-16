# Estratégias aprovadas e quase aprovadas no ouro (XAU)

Compilado em 16/12/2026 a partir de `estrategias/aprovadas.md`, `estrategias/study_veredito.txt` e dos relatórios em `estrategias/*/relatorio.md`. Referência buy & hold (B&H) do XAU no período: **CAGR +13%, Sharpe 0,82**, terços +8% / +5% / +31%.

Critério novo (itens 1 a 4): CAGR > 0, Sharpe ≥ B&H, t > 2, positiva em cada terço, positiva com spread 4× e sem funding; depois, filtro de correlação (|corr| < 0,5 com as já aceitas).

Atenção: quase todas as XAU são seguidoras de tendência muito correlacionadas entre si (corr 0,5 a 0,9) e ganham pouco acima do B&H. Muitas foram escolhidas como melhor célula de grades grandes, então parte passa por acaso.

## 1. Aprovadas

| Estratégia | TF | Configuração | CAGR | Sharpe | DD | t | Terços | Spread 4× | Sem funding | Fonte |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- |
| Trailing SL [QuantNomad] | 4h | stop 2% do close | +18% | 1,06 | −17% | 3,04 | +12% / +8% / +32% | +16% | +18% | Lote 7 |
| Heikin-Ashi PSAR | 1h | start 0,01, inc 0,01, max 0,1 | +17% | 1,05 | −22% | 3,24 | +10% / +14% / +32% | +7% | +18% | Lote 14 |
| Open Close Cross R5.1 | 1h | HULL 13, x5 | +16% | 1,00 | −26% | 2,65 | +17% / +1% / +25% | +9% | +17% | Lote 3 |
| **Vortex Breakout** (adotada em 14/12) | 1h | BB(20; 0,5) + Vortex 14, swing k=2, pullback 2, trailing 1/3 do SL | +4,6 bp/trade treino, **+9,0 bp validação** | 0,97 / 1,32 | — | — | +5,1 / +4,0 / +9,8 bp | aguenta custo 3× | — | `vortex_breakout/relatorio.md` |

Motivos:
- **Trailing SL 4h:** passa em todos os itens, menor DD e melhor robustez a custo (+16% com spread 4×). Platô estável de 1,75% a 2,5%.
- **Heikin-Ashi PSAR 1h:** passa em tudo; único com 2º terço forte (+14%), mas sensível a custo (cai para +7% com spread 4×).
- **Open Close Cross 1h:** passa, mas no limite: 2º terço quase zero (+1%), t 2,65 e DD −26%.
- **Vortex Breakout 1h:** long e short positivos, bate controle aleatório, 22/24 células vizinhas positivas; nos candles da própria Lighter em 2026: +13,6 bp/trade, Sharpe 2,5 (286 trades). Reprovada nos outros 4 ativos.

## 2. Passam, mas redundantes (reserva para o paper)

Passam nos itens 1 a 4, mas têm corr ≥ 0,5 com uma aprovada.

| Estratégia | TF | Config | CAGR | Sharpe | t | Corr (com) |
| --- | --- | --- | ---: | ---: | ---: | --- |
| Trailing SL | 1h | 2% | +16% | 1,00 | 3,25 | 0,78 (Trailing SL 4h) |
| Real Turtle (PSAR) | 1h | nb 1, start 0,01, max 0,1 | +15% | 0,96 | 3,40 | 0,86 (HA PSAR) |
| Trailing SL | 30m | 2% | +16% | 0,95 | 4,42 | 0,70 (Trailing SL 4h) |
| Swing Parabolic SAR | 1h | 0,01 / 0,01 / 0,1 | +15% | 0,93 | 4,17 | 0,67 (HA PSAR) |
| Trailing SL | 15m | 2% | +15% | 0,93 | 3,99 | 0,64 (Trailing SL 4h) |
| PMax on RSI w T3 | 30m | mult 1,5, tl 20 | +14% | 0,90 | 3,02 | 0,54 (HA PSAR) |
| Twin OTT | 30m | VAR20 p.5 c0 | +14% | 0,87 | 2,30 | 0,65 (Trailing SL 4h) |
| Twin OTT | 30m | VAR20 p1 c.005 | +14% | 0,86 | 2,62 | 0,78 (Trailing SL 4h) |
| TSI CCI Hull | 15m | padrão | +13% | 0,83 | 2,78 | 0,61 (HA PSAR) |

## 3. Resgatadas pela métrica corrigida (cautela maior)

Melhores células de grades grandes, fora da robustez completa. Passam no critério com corr < 0,5.

| # | Célula | CAGR | Sharpe | DD | t | Terços | Spread 4× |
| --- | --- | ---: | ---: | ---: | ---: | --- | ---: |
| R35 | Keltner XAU 1D, 81/2,5, tp 6% sl 2%, tendência | +6% | 1,11 | −7% | 2,90 | +3 / +4 / +9% | +5% |
| R36 | ATR "god" XAU 4h, sl 4,5 rr 1,5, sem filtros | +11% | 1,11 | −13% | 2,72 | +6 / +2 / +27% | +10% |
| R52 | STB XAU 4h, tp 3% | +11% | 0,94 | −20% | 3,96 | +10 / +2 / +26% | +9% |
| R54 | HVC XAU 1h, h100 | +14% | 0,87 | −23% | 3,22 | +11 / +7 / +26% | +8% |
| R55 | ATR "god" XAU 4h, sl 2 rr 2, com filtros | +3% | 0,85 | −4% | 3,27 | +3 / +1 / +3% | +3% |
| R56 | SICH XAU 4h, rr 2, só comprado | +8% | 0,84 | −15% | 2,30 | +7 / +5 / +12% | +8% |
| R57 | PST XAU 1h, af 0,01 | +13% | 0,84 | −19% | 2,22 | +3 / +7 / +38% | +5% |

Motivo do status: passam, mas o CAGR fica abaixo do B&H na maioria e o 2º terço é fraco; servem como diversificação de baixo DD (R35, R55), não como motor de retorno.

## 4. Quase aprovadas (falham em um item só)

| Estratégia | TF | Config | CAGR | Sharpe | t | Terços | Falha |
| --- | --- | --- | ---: | ---: | ---: | --- | --- |
| Pivot Point Reversal + RSI | 1h | lb 6, rb 3 | +19% | 1,13 | 4,61 | +22 / −4 / +43% | negativo no 2º terço |
| HVC | 30m | padrão | +18% | 1,05 | 4,41 | +21 / −6 / +44% | negativo no 2º terço |
| TDI | 1h | strength 1 | +17% | 1,06 | 4,33 | +9 / −2 / +56% | negativo no 2º terço |
| RSI-MA (invertido) | 30m | rl 8, ml 34 | +16% | 0,96 | 3,36 | +17 / −4 / +39% | negativo no 2º terço |
| PSAR (Real Turtle) | 4h | nb 1, 0,01 / 0,1 | +15% | 0,92 | 2,68 | +19 / −2 / +31% | negativo no 2º terço |
| MA 20/50 | 30m | f 20, s 50 | +15% | 0,94 | 3,64 | +12 / −2 / +43% | negativo no 2º terço |
| TM (sl 2%, rr 2) | 1h | sem filtros | +15% | 0,98 | 3,25 | +12 / −4 / +42% | negativo no 2º terço |
| HVC | 15m | ln 100 | +15% | 0,89 | 4,04 | +22 / −8 / +34% | negativo no 2º terço |
| Simple RSI-MA | 30m | rl 20, ml 20 | +14% | 0,88 | 2,61 | +17 / −3 / +31% | negativo no 2º terço |
| BB Breakout | 1h | 20, 1,0 | +14% | 0,86 | 3,36 | +15 / −1 / +30% | negativo no 2º terço |
| SR | 1h | padrão | +14% | 0,84 | 1,97 | +17 / +1 / +23% | t ≤ 2 (no limite) |
| SBS (sessão) | 30m | sl 1% | +11% | 0,85 | 2,76 | +12 / +5 / +16% | negativa com spread 4× (−5%) |
| SCE | 30m | sl 0,5%, tp 2,5% | +11% | 0,85 | 3,66 | +7 / +1 / +31% | negativa com spread 4× (−5%) |
| Twin OTT | 15m | VAR20 p1 c.005 | +13% | 0,80 | 2,86 | +12 / +8 / +18% | Sharpe abaixo do B&H (0,82) |
| Twin OTT | 15m | VAR40 p1 c.005 | +12% | 0,77 | 2,13 | +6 / +4 / +24% | Sharpe abaixo do B&H |

Padrão: o 2º terço (fase lateral do ouro, B&H +5%) é onde quase todas tropeçam.

## 5. Ideias com sinal, não estratégias (filtros / acompanhar)

- **Dia da semana:** XAU sexta +10,6 bp, t 1,9, positiva em 7 de 8 anos. Sugerido como filtro "comprado só qui/sex" nas aprovadas, não isolado. (`dia_da_semana`)
- **Funding XAU x PAXG na Lighter:** long PAXG / short XAU recebe ~+3,9% a.a. líquido, mas o funding fica negativo em 32% das horas e a base oscila até 3,4% em 7 dias. (`funding_xau_paxg`)
- **Par XAU/XAG:** reprovado; só o "fund3d" (lado que recebe funding, média 3d) vale papel com mais histórico. (`ls_xau_xag`)

## 6. Reprovadas no XAU (para não retestar)

Tendência com vol-alvo (Sharpe 0,7–0,85, perto do B&H), sazonalidade mensal, hora do dia (pico das 18h é artefato de spread na reabertura), arbitragem de preço XAU/PAXG (sem lucro executável).
