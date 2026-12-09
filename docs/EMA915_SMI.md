# EMA 9/15 + SMI (K7 D2 EMA2) — vídeo "Trading Data"

**Veredito: reprovada nos 5 ativos.** Único resultado positivo (ETH 15m) é frágil e não passa no protocolo.

## Implementação (`scripts/study_ema915smi.py`)
- Cruzamento EMA9×EMA15 (gatilho na própria barra do cruzamento, W=0, ou até 3 barras depois, W=3), ambas EMAs inclinadas a favor.
- SMI (TradingView: K7, D2, sinal EMA2) acima do sinal e subindo; pula se |SMI|>60 perdendo inclinação. Também rodado **sem** o filtro SMI.
- Gatilho: fechamento acima (abaixo) das duas EMAs; ordem na abertura seguinte. Stop na mínima (máxima) do candle anterior.
- Saídas: X = cruzamento contrário · E15 = fechamento do lado errado da EMA15 · TR = trailing na mínima/máxima anterior · RR1/RR2 = alvo 1R/2R.
- Timeframes 1m, 5m, 15m. Custo Lighter por perna (`CUSTO`) + funding (`FUND`). Grade: 300 células (`results/study_ema915smi_grid.csv`).

## Resultado — melhor célula (bp líquidos por trade) por ativo/TF
| ativo | 1m | 5m | 15m |
|---|---|---|---|
| XAU | -1,4 | -1,4 | -0,2 |
| US100 | -2,1 | -1,5 | +0,2 |
| WTI | -1,9 | -0,9 | -1,7 |
| BTC | -0,4 | -0,6 | -0,2 |
| ETH | 0,0 | +0,5 | **+3,7** |

Setup literal (W=0, com SMI, saída X): negativo em tudo exceto ETH 15m (+3,7 bp, PF 1,09, 7 mil trades) e US100 15m (+0,2 bp, irrelevante). No 1m o bruto fica perto de zero e o custo mata (PF ~0,6–0,9). Acerto de ~23%: o stop no candle anterior é muito curto.

## Por que ETH 15m não conta
- Edge concentrado em 2 anos (2021: +11 bp, 2025: +14 bp); 2020 e 2022 negativos.
- Quase tudo vem dos longs (+7,2 bp) — shorts ~0. É tendência de alta do ETH capturada por cruzamento de média, não o setup.
- PF 1,09 com 23% de acerto: margem fina, sem confirmação em BTC (mesmo regime de mercado).
- O filtro SMI agrega pouco (sem SMI: +2,6 bp).

Detalhes: `results/study_ema915smi_eth15_rob.txt`.
