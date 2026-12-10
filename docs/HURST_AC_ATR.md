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
