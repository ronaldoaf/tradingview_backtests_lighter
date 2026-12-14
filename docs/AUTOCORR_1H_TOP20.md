# Autocorrelação dos retornos de 1h: top 20 cripto da Binance (sem viés de sobrevivência)

**Veredito: reprovada.** A autocorrelação de 1h existe (é levemente negativa), mas medir a autocorrelação recente não ajuda a escolher entre seguir ou reverter o movimento. Nos 5 ativos também não passa.

## Universo
- 721 pares USDT da Binance, **incluindo 199 deslistados** (LUNA, FTT, BCHABC etc.).
- Todo mês, as 20 de maior volume em USDT nas 4 semanas encerradas 1 semana antes do início do mês (só dados disponíveis na época). Fora: stablecoins, ouro tokenizado e ações tokenizadas (NVDAB, SPCXB...).
- 215 moedas passaram pelo top 20 entre 02/2019 e 12/2026. Candles de 1h da API pública da Binance. Retornos acima de 40% numa hora (relistagens) são descartados.
- Treino 02/2019 a 12/2022, validação 2023 a 12/2026.

## 1. Nível da autocorrelação (pooled, só moedas do top 20 do mês)
| lag (h) | treino | validação |
|---|---|---|
| 1 | -0,035 | -0,013 |
| 2 | -0,029 | -0,013 |
| 3 | -0,006 | -0,004 |
| 24 | -0,045 | -0,020 |

Reversão leve, que perdeu força pela metade depois de 2023.

## 2. A autocorrelação é persistente? (bloco k contra bloco k+1, mesma moeda)
| janela | treino | validação |
|---|---|---|
| 24h | -0,01 | -0,02 |
| 72h | 0,03 | 0,01 |
| 168h | 0,08 | 0,06 |
| 336h | 0,10 | 0,05 |

A autocorrelação de uma janela praticamente não prevê a da janela seguinte. Esse é o motivo de fundo do fracasso: sem persistência, não há como usá-la como regime.

## 3. Estratégia
Sinal = sinal(autocorrelação dos últimos W h) × sinal(retorno das últimas L h), só quando |AC| > k. Rebalanceia a cada H h, pesos iguais entre as moedas do top 20, custo de 5 bps por lado. Grade W ∈ {24,72,168,336}, L ∈ {1,3,6}, k ∈ {0; 0,05; 0,1}, H ∈ {1,4,24} = 108 variações. Comparação com os dois placebos naturais: **sempre momentum** e **sempre reversão**, com o mesmo L, H e filtro.

| modo | Sharpe treino > 0 | Sharpe validação > 0 (líquido) | validação bruto > 0 |
|---|---|---|---|
| AC condicional | 28% | **9%** | 54% |
| sempre momentum | 0% | 0% | 0% |
| sempre reversão | 33% | 34% | 100% |

- A versão por autocorrelação supera o melhor placebo (momentum ou reversão fixos) em **6% das variações no treino e 4% na validação** (bruto). Ou seja, ela só piora a reversão simples.
- A melhor no treino (W=24, L=6, H=24, Sharpe 1,28) dá **-0,61** na validação.

## 4. Os 5 ativos (mesma grade, custo da Lighter)
| ativo | AC lag 1 treino / valid. | AC Sharpe valid. > 0 | AC > placebo (valid.) | melhor do treino → validação |
|---|---|---|---|---|
| XAU | -0,003 / -0,016 | 12% | 12% | 1,10 → 0,00 |
| US100 | -0,025 / 0,000 | 5% | 5% | 0,86 → -0,62 |
| WTI | 0,004 / -0,001 | 10% | 2% | 1,08 → -0,64 |
| BTC | -0,016 / -0,018 | 23% | 12% | 1,66 → 0,22 |
| ETH | -0,007 / -0,002 | 31% | 14% | 1,52 → 0,40 |

Nenhum passa.

## 5. Achado lateral (não é autocorrelação)
A reversão simples "contra o candle das 23h UTC, segura 24h" no top 20 dá Sharpe 1,25 no treino e 1,33 na validação, mas **só nessa hora**: nas outras 23 fases a mediana é negativa (-0,28 / -0,34), e 2026 até agora está em -28%. Placebo de sinal aleatório: p95 do Sharpe = -0,12. Queda máxima de 0,95 em log-retorno acumulado (cerca de -61%) a 1x, então não é operável como está. É um efeito de horário (fechamento diário da Binance), que já tem linha própria de estudo no projeto (hora do dia). Fica como pista, não como estratégia. Ver `results/autocorr_1h/rev_fases.csv`.

## Arquivos
- `scripts/autocorr_1h/`: `dl.py` (download), `uni.py` (universo mensal), `ac.py` (níveis e persistência), `strat.py` (grade cripto), `ativos5.py` (5 ativos), `rev.py` (fases e placebo da reversão).
- `results/autocorr_1h/`: `top20_mensal.csv`, `res_A.csv`, `res_B.csv`, `grid_cripto.csv`, `grid_5ativos.csv`, `rev_fases.csv`.
