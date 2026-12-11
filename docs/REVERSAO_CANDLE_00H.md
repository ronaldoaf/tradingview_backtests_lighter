# Reversão do candle das 00h UTC, hold 24h (top 20 cripto Binance e 5 ativos)

**Regra:** no fechamento do candle de 1h que abre às 00:00 UTC (o primeiro do dia da Binance), abre posição contrária à direção desse candle em cada moeda do top 20 do mês, com pesos iguais e 1x no total. Segura 24h e repete. Universo, dados e divisão treino/validação são os mesmos de `AUTOCORR_1H_TOP20.md`.

> Correção do relatório anterior: o candle é o das **00h UTC** (00:00–01:00), não o das 23h.

**Custos:** custo real por moeda medido na Lighter (`custo_lighter.csv`, ordem de US$5k, limitado a 30 bps). As 146 moedas sem mercado na Lighter (em geral deslistadas) usam 10 bps por lado. Funding não está incluído: a posição é quase neutra entre long e short, então o efeito tende a ser pequeno.

**Veredito: promissora só em cripto.** Passa no top 20, no BTC e no ETH. Reprovada em XAU e US100, e fraca no WTI. Tem dois problemas sérios: o efeito só aparece numa hora isolada e a queda máxima é de 61%.

## Top 20: resultado líquido
| | treino 2019-22 | validação 2023-26 |
|---|---|---|
| Sharpe | 1,22 | 1,38 |
| custo ×2 (período todo) | Sharpe 0,94, queda máx. -66% | |

Por ano (soma de log-retornos, líquido / bruto): 2019 0,18/0,47 · 2020 0,81/1,10 · 2021 1,21/1,48 · 2022 1,46/1,66 · 2023 0,80/0,99 · 2024 0,94/1,12 · 2025 1,32/1,46 · **2026 -0,22/-0,11**.

## Horas vizinhas e hold (Sharpe treino / validação)
| hora | hold 6h | hold 12h | hold 24h |
|---|---|---|---|
| 23h | -0,01 / -1,10 | 0,58 / -1,47 | 0,56 / -0,49 |
| **00h** | 0,12 / 0,35 | 0,54 / 0,72 | **1,22 / 1,38** |
| 01h | -0,80 / -0,22 | -0,73 / -0,03 | -0,92 / -0,29 |

Nas outras 21 horas o resultado fica em geral negativo (grade completa em `results/autocorr_1h/rev2_grade.csv`). O pico é isolado e não aparece nas horas vizinhas, o que é um alerta de mineração de dados. Ele resistiu de 2023 a 2025 fora da amostra, mas não em 2026.

## Placebo
Mesmo horário e mesmo hold, com direção aleatória por moeda e por dia, em 100 sorteios: p95 do Sharpe = -0,31, máximo = 0,31. O real dá 1,26.

## Queda de 61% e 2026
- **Queda máxima de -61%** entre 18/02/2020 e 06/04/2020, no crash da Covid. Reverter o movimento perde muito quando todas as moedas seguem na mesma direção por dias seguidos.
- **2026: -22% líquido**, concentrado em janeiro (-23%) e fevereiro (-14%). Nesse período o candle das 00h passou a continuar em vez de reverter. Desde julho o resultado voltou a ser positivo (jul +5%, ago +6%, out +15%, nov +7%, dez +9% até agora). Por isso 2026 é um ano ruim e não uma quebra comprovada do efeito.

## 5 ativos (mesma regra, um ativo por vez, custo da Lighter)
| ativo | 00h treino | 00h validação |
|---|---|---|
| BTC | 1,01 | 0,67 |
| ETH | 0,85 | 1,00 |
| US100 | 0,20 | -0,41 |
| WTI | 0,25 | 0,45 |
| XAU | -0,81 | -0,63 |

Em BTC e ETH o efeito se confirma. Em US100, WTI e XAU a hora 00h UTC não tem significado especial (o fechamento diário desses mercados é em outro horário) e o resultado é ruído. Ver `rev2_5ativos.csv`.

## Próximos passos possíveis
Stop por queda ou filtro de regime para evitar crashes como o da Covid; checar o funding na VPS; e rodar em modo sombra antes de usar dinheiro real.

Scripts: `scripts/autocorr_1h/rev2.py` e `rev5.py`.

## Stops (top 20, custo real)
Todos os stops são executados no fechamento de 1h (os dados são de 1h, então o resultado é um pouco pior que um stop executado dentro da barra). Grade completa em `results/autocorr_1h/stop_grade.csv`.

| variante | Sharpe treino | Sharpe valid. | queda máx. treino | queda máx. valid. | 2026 |
|---|---|---|---|---|---|
| sem stop | 1,22 | 1,38 | -61% | -47% | -24% |
| stop por moeda 5% | 1,69 | 0,84 | -48% | -41% | -24% |
| stop por moeda 20% | 1,37 | 1,30 | -54% | -47% | -25% |
| stop diário da carteira 3% | 1,56 | 1,02 | -55% | -45% | -40% |
| disjuntor de queda de 20% | 1,10 | 0,90 | -39% | -45% | -35% |
| **curva acima da média de 50 dias** | 1,22 | 1,44 | -52% | -38% | **+14%** |

- **Stops clássicos (por moeda ou diário) não servem.** Eles melhoram o treino, mas pioram a validação, como costuma acontecer em estratégias de reversão: o stop corta justamente a posição que ia reverter. A queda de 2026 continua igual.
- O disjuntor por queda máxima liga tarde e volta tarde.
- **O filtro de curva de capital funciona:** opera só quando a curva sombra da estratégia está acima da sua média de N dias. Esse filtro é robusto em N de 30 a 150, com Sharpe de validação entre 1,11 e 1,52, 2026 entre 0% e +24% e queda máxima de validação entre -29% e -40%. Ele não resolve a queda da Covid em 2020, que continua entre -38% e -59% conforme o N.
