# Hurst + Autocorrelação + ATR (IQ Capital) — REPROVADA

**Fonte:** vídeo do IQCapital ("This Guy QUIT His Job for PROP TRADING…"), indicadores
"Trader MATH (Hurst Exponent / Autocorrelation Adapted) [IQ Capital]".
Script: `scripts/study_hurst_ac.py` · grade: `results/hurst_ac_grid.csv`.

## Implementação

Os dois indicadores do TradingView são **protected source**: o código não é visível. Usei
implementações padrão, o que pode diferir da versão "Adapted":

- **Hurst**: variância agregada dos log-retornos na janela N (escalas 1, 2, 4, 8 barras), H = inclinação/2.
- **Autocorrelação**: correlação lag-1 dos log-retornos na janela N.
- **ATR(14)** Wilder.

Regras: tendência = H > 0,55 e AC > 0, entra no sentido do retorno das últimas 10 barras;
reversão = H < 0,45 e AC < 0, entra contra. Sinal no fechamento, entrada na abertura seguinte,
SL/TP em múltiplos do ATR resolvidos no M1 (stop primeiro no empate), saída por tempo após 48 barras.
Custos: spread e funding da Lighter (`CUSTO`/`FUND`), 2 pernas.

Grade: 5 ativos × TF {15m, 1h, 4h} × N {50, 100, 200} × modo {tendência, reversão} ×
SL/TP {1/2, 1,5/3, 1/1, 2/2} = 360 células. Treino = 60% inicial, validação = 40% final.
Controle: 200 sorteios de entradas aleatórias com mesmo lado, mesmo SL/TP e mesmo limite de tempo.

## Resultado

| Ativo | mediana bp/trade tendência (treino → valid) | reversão (treino → valid) | células com p<0,05 na validação |
| --- | --- | --- | --- |
| XAU | −2,7 → −1,6 | −1,9 → −3,0 | 1% |
| US100 | −1,7 → −1,9 | −2,4 → −3,4 | 4% |
| WTI | −4,4 → −2,4 | −1,0 → −2,5 | 0% |
| BTC | +8,6 → −0,5 | −1,6 → −2,0 | 3% |
| ETH | +0,6 → +1,5 | −4,6 → −3,5 | 11% |

- **Reversão** perde em todos os ativos.
- A **melhor célula do treino** de cada ativo não se sustenta: nenhuma bate o controle na
  validação (p de 0,2 a 0,96), exceto US100 4h N=100 1,5/3 (79 trades, p=0,045, isolada).
- Só 2 de 360 células são positivas e batem o controle (p<0,1) **nos dois** períodos,
  número compatível com acaso: BTC 15m N=200 2/2 (+7 bp/trade) e ETH 15m N=50 2/2 (+8,6 bp).
  No BTC, os vizinhos N=50/100 morrem na validação. No **ETH 15m tendência** a validação é
  positiva em quase toda a vizinhança (+3 a +10 bp, 800–1500 trades), mas o treino é
  fraco ou negativo. É o único ponto que talvez mereça um segundo olhar, como momentum de
  ETH em 15m, e não como confirmação do filtro de Hurst.

**Veredito:** reprovada. O filtro de regime não acrescenta vantagem consistente ao acaso
com a mesma gestão de ATR em nenhum dos 5 ativos.

## Desdobramento: mapas de calor e o sintético BTC/ETH

Mapas 5×5 (quintis de Hurst ou AC × quintis do retorno das 4h anteriores → retorno médio das
4h seguintes), 15m, N=100, nos 5 ativos (`scripts/heatmap_hurst_ac.py`). Padrão "persistente
continua, antipersistente reverte" aparece fraco em BTC, ETH e US100, nada no XAU, invertido
no WTI. Nenhuma célula com |t|>2 nos ativos isolados.

No **sintético BTC/ETH** apareceu o canto "queda forte da razão + AC alta → continua caindo"
(−0,13% em 4h, t=−2,8). Regra testada (`scripts/study_btceth_ac.py`): se o retorno 4h da razão
está abaixo do quantil qp **e** a AC lag-1 (janela N) acima do quantil qx — limiares medidos só
no treino — vende a razão (long ETH / short BTC) na barra seguinte por 4h, sem sobreposição.
Custo 4 pernas (1,7 bp), funding ignorado (o líquido BTC-short/ETH-long é ~0,3%/ano).
Controle: 2000 sorteios de vendas da razão em barras aleatórias do mesmo período.
Treino 2020-01 → 2024-01, validação 2024-01 → 2026-09.

| N | Regra | Treino bp / p_ctl | Validação bp / anual / DD / p_ctl |
| --- | --- | --- | --- |
| 200 | ret<q20, AC>q80 | +6,5 / 0,014 | +5,5 / +13% / −13% / 0,003 |
| 200 | ret<q10, AC>q80 | +10,1 / 0,004 | +11,1 / +15% / −7% / 0,001 |
| 200 | ret<q20, AC>q90 | +12,4 / 0,003 | +10,9 / +14% / −13% / 0,002 |
| 100 | ret<q10, AC>q80 | +9,2 / 0,007 | +5,8 / +9% / −12% / 0,019 |
| 50 | ret<q20, AC>q80 | +6,2 / 0,012 | +3,4 / +9% / −17% / 0,027 |
| — | só ret<q10 (sem filtro) | +4,8 / 0,017 | +2,5 / +9% / −29% / 0,025 |

Com AC, 9 de 12 variantes ficam positivas na validação e a janela N=200 se sustenta em
todos os cortes extremos. A versão com Hurst no lugar da AC é mais fraca e instável (N=50
morre na validação). **Candidata**, não aprovada: falta checar por ano, custo real do par na
Lighter (VPS) e execução simultânea das duas pernas.

### Variantes do cálculo da AC (`scripts/study_btceth_ac_variantes.py`)

8 cálculos × N {100, 200, 400} × 3 regras, limiares do treino. Média por cálculo:

| Cálculo | Treino bp | Valid bp | células p<0,05 treino | valid |
| --- | --- | --- | --- | --- |
| exponencial (EWM span=N) | +8,5 | +6,4 | 89% | 89% |
| lag1 (base) | +8,3 | +6,4 | 67% | 89% |
| winsorizado 3σ | +7,9 | +7,7 | 78% | 89% |
| soma lags 1–4 | +6,9 | +4,9 | 56% | 44% |
| retornos de 1h | +6,9 | +1,0 | 56% | 0% |
| sinal dos retornos | +6,2 | +2,9 | 56% | 44% |
| lag4 | +2,3 | −0,4 | 11% | 11% |
| lag2 | −0,7 | +0,5 | 0% | 0% |

O efeito está no lag 1 (barra de 15m imediatamente anterior); lags maiores e retornos de 1h
não carregam. Winsorizar e ponderar exponencialmente mantêm ou melhoram a validação.

### Variantes do cálculo de Hurst (`scripts/study_btceth_hurst_variantes.py`)

Mesmo protocolo, com H no lugar da AC. Média por cálculo:

| Cálculo | Treino bp | Valid bp | p<0,05 treino | valid |
| --- | --- | --- | --- | --- |
| var. agregada k=1,2 (VR2) | +7,5 | +6,3 | 67% | 89% |
| momento absoluto | +5,8 | +5,5 | 33% | 67% |
| var. agregada k=1..16 | +7,3 | +3,8 | 78% | 44% |
| exponencial | +9,9 | +3,5 | 78% | 44% |
| winsorizado | +9,3 | +2,6 | 100% | 11% |
| var. agregada k=1..8 (base) | +6,0 | +2,3 | 56% | 22% |
| R/S clássico | +4,4 | +1,1 | 56% | 22% |

A única variante de Hurst que se sustenta é a VR2, que é matematicamente quase a própria
autocorrelação lag-1 (H ≈ ½ + ½·log₂(1+ρ₁)). Hurst de escala mais longa (R/S, k até 8 ou 16)
dilui o sinal. Conclusão: o efeito é a autocorrelação lag-1 de 15m; o Hurst não acrescenta.
Adotada: AC lag-1 winsorizada (3σ), N=200.

### Sensibilidade ao timeframe (`scripts/study_btceth_ac_tf.py`)

AC winsorizada, horizonte de 4h mantido, N {100, 200, 400} barras, 3 regras:

| TF | Treino bp | Valid bp | Valid anual | células p<0,05 valid |
| --- | --- | --- | --- | --- |
| 10min | +11,4 | −3,2 | −6,8% | 0% |
| **15min** | +7,8 | **+7,7** | **+11,6%** | **89%** |
| 20min | +7,3 | −1,0 | −1,1% | 0% |

**Alerta:** o sinal só existe em 15m. Em 10m e 20m o treino é positivo mas a validação
morre. Um efeito real de "continuação após queda forte com autocorrelação alta" deveria
aparecer, ainda que mais fraco, nos timeframes vizinhos. Isso aproxima a candidata de um
artefato do timeframe (ou de sorte) e pesa contra a aprovação.

### Grade de 15m deslocada (`scripts/study_btceth_ac_offset.py`)

| Offset | Treino bp | Valid bp | Valid anual | células p<0,05 valid |
| --- | --- | --- | --- | --- |
| :00 | +7,8 | +7,7 | +11,6% | 89% |
| :02 | +5,4 | +4,8 | +8,6% | 78% |
| :05 | +6,4 | +3,4 | +6,2% | 56% |
| :07 | +2,3 | +3,1 | +5,3% | 56% |
| :10 | +5,2 | −1,8 | −2,9% | 0% |
| :12 | +0,9 | −0,1 | +0,1% | 11% |

O resultado depende de onde a barra começa: forte em :00, decai e some em :10/:12. Parte do
"edge" é da grade alinhada ao relógio, não um efeito estrutural. **Veredito: reprovada** —
frágil a timeframe e a fase da barra; não vale levar para paper.

### AC exponencial: mesma bateria (`scripts/study_btceth_acewm_robustez.py`)

Valid bp médio: 15m :00 +6,4 (89% p<0,05) · :02 +1,8 · :05 +1,4 · :07 +2,4 · :10 0,0 · :12 −1,4 ·
10m −1,7 · 20m −4,6. Ainda mais dependente da grade :00 do que a winsorizada. Não muda o veredito.
