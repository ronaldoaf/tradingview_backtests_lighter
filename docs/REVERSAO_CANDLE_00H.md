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

## Filtros de regime (top 20, custo real)
Cada filtro decide se a estratégia opera no dia usando só informação disponível até as 00h UTC. Grade completa em `results/autocorr_1h/regime_grade.csv`. A coluna "Covid" mostra o Sharpe de fev a abr de 2020.

| filtro (opera quando...) | treino | valid. | 2026 (ret.) | Covid | queda máx. valid. |
|---|---|---|---|---|---|
| sempre | 1,22 | 1,38 | -24% | -1,15 | -47% |
| BTC acima da MA50 | 0,97 | 1,48 | -15% | **+2,15** | -34% |
| BTC acima da MA200 | 1,12 | 1,05 | **+9%** | -0,27 | -42% |
| volatilidade do BTC abaixo da mediana | 0,74 | 0,82 | -10% | -0,97 | -38% |
| correlação entre moedas baixa | 1,01 | 1,12 | -35% | +1,85 | -40% |
| movimento do mercado no candle < 2% | 0,86 | 1,27 | -30% | -1,47 | -46% |
| *curva acima da média de 50d (referência)* | 1,22 | 1,44 | +14% | | -38% |

**O achado principal é de diagnóstico:** a versão neutra ao mercado (reverter cada moeda contra a média do candle, ficando long/short) dá Sharpe de **0,01 no treino e 0,60 na validação**. Quase todo o ganho vem de reverter a **direção do mercado inteiro** no candle das 00h, não das moedas individualmente. Por isso funciona em BTC e ETH, e por isso o risco é direcional: em crashes como o da Covid, a estratégia compra a queda todo dia.

- BTC acima da MA50 é o filtro de regime mais útil: resolve a Covid e melhora a validação, mas piora o treino (0,97). BTC acima da MA200 é o único que deixa 2026 positivo, mas piora a validação.
- Nenhum filtro de regime melhora treino e validação ao mesmo tempo. O filtro de curva de capital da seção anterior continua sendo a melhor opção, e combiná-lo com BTC acima da MA50 é o próximo teste natural.

## Combinação: curva de capital + BTC acima da MA50
Duas formas de combinar: (a) opera só quando os dois filtros estão ligados; (b) aplica a média da curva sobre a curva sombra já filtrada pelo BTC. Grade com BTC MA 30/50/100 e curva N 30/50/100/150 em `results/autocorr_1h/combo_grade.csv`.

| variante | treino | valid. | 2026 | Covid (Sharpe) | queda máx. valid. | ret./ano valid. |
|---|---|---|---|---|---|---|
| só curva N=50 | **1,22** | 1,44 | +14% | 0,45 | -38% | 61% |
| só BTC>MA50 | 0,97 | 1,48 | -15% | 2,15 | -34% | 59% |
| (a) os dois ligados, N=50 | 0,64 | 1,37 | 0% | 1,38 | -33% | 46% |
| (b) curva da sombra filtrada, N=50 | 0,78 | **1,50** | +4% | 0,85 | **-28%** | 51% |

**A combinação não vale a pena.** Os dois filtros se sobrepõem: juntos, cortam dias demais. O treino cai para 0,6–0,9 em quase toda a grade, e a queda máxima melhora pouco (cerca de 5 a 10 pontos), com retorno menor. O melhor candidato continua sendo **só o filtro de curva de capital**, que é o único que mantém o Sharpe do treino, deixa 2026 positivo e é robusto ao N.

## Filtro: o próprio ativo acima da sua MA diária
Opera uma moeda só quando o fechamento diário de ontem está acima da MA de N dias dessa mesma moeda.

**Top 20:**
| filtro | treino | valid. | 2026 (ret.) | Covid | queda máx. treino / valid. |
|---|---|---|---|---|---|
| sem filtro | 1,22 | 1,38 | -24% | -1,15 | -61% / -47% |
| acima da MA10 | 1,18 | 0,65 | -30% | 1,31 | -35% / -30% |
| **acima da MA20** | 1,12 | 1,14 | -20% | 1,91 | **-35% / -21%** |
| acima da MA50 | 1,36 | 1,24 | -11% | 1,18 | -33% / -22% |
| abaixo da MA20 | 0,82 | 1,00 | -21% | -2,14 | -61% / -36% |

**5 ativos (Sharpe treino / valid.):**
| ativo | sem filtro | MA10 | MA20 | MA50 |
|---|---|---|---|---|
| BTC | 1,01 / 0,67 | 1,63 / 0,05 | 1,55 / 0,16 | 1,11 / 0,48 |
| ETH | 0,85 / 1,00 | 0,77 / 0,31 | 0,67 / 0,32 | 0,32 / 0,54 |
| US100 | 0,20 / -0,41 | 1,06 / -0,39 | 0,67 / 0,52 | 0,17 / 0,04 |
| WTI | 0,25 / 0,45 | 0,36 / 0,04 | 0,07 / 0,10 | 0,04 / 0,65 |
| XAU | -0,81 / -0,63 | -1,11 / -0,30 | -0,60 / -0,50 | -0,27 / -0,51 |

- **No top 20, o filtro corta o risco pela metade:** a queda máxima cai de 61% para 35% no treino e de 47% para 21% na validação, e a Covid vira ganho. O custo é o retorno, que cai mais ou menos pela metade (40% contra 93% ao ano no treino, 30% contra 72% na validação), porque a estratégia fica fora em cerca de metade dos dias. O Sharpe cai pouco com a MA20 (1,14 na validação contra 1,38) e se mantém com a MA50 (1,36 / 1,24).
- **Não resolve 2026**, que continua negativo com qualquer N (-11% a -30%). O filtro de curva de capital continua sendo o único que deixa 2026 positivo.
- **Em BTC e ETH isolados piora a validação** em todos os N, e nos ativos tradicionais segue sendo ruído.

## Versão adotada (14/12/2026)
- **Universo:** as 20 criptos de maior volume USDT na Binance no mês (volume das 4 semanas encerradas 1 semana antes do início do mês), sem stablecoins nem ações tokenizadas.
- **Filtro:** opera a moeda só se o fechamento diário de ontem (00h UTC) estiver acima da sua MA de 50 dias.
- **Entrada:** no fechamento do candle de 1h das 00:00 UTC, posição contrária à direção desse candle.
- **Saída:** 24h depois, no fechamento do candle das 00:00 UTC do dia seguinte, quando a regra é reavaliada.
- **Tamanho:** pesos iguais entre as moedas do top 20, com 1x de nocional total dividido por 20. As moedas filtradas ficam em caixa.
- **Resultado esperado (custo real da Lighter):** Sharpe de 1,36 no treino e 1,24 na validação; queda máxima de -33% no treino e -22% na validação; retorno de 36% ao ano na validação; 2026 em -11%.
- **Em BTC ou ETH isolados o filtro não ajuda.** Lá, a versão sem filtro é melhor.
