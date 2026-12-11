# Filtro de open interest e funding nas 34 aprovadas

**Veredito: reprovado.** Pular (ou reduzir) entradas quando o funding está no extremo contra o trade, ou quando o OI deu um salto, não melhora as aprovadas. No agregado fica igual ao placebo (exclusões aleatórias com a mesma taxa) ou pior. Os filtros de OI pioram de forma consistente no ETH: os trades que eles cortam ganham *mais* que a média, porque salto de OI anda junto com as tendências que essas estratégias pegam.

## Dados

- Trades das 34 aprovadas (`results/study_veredito.csv`, carteira = True), rodadas de novo no período todo: 3 no ouro, 8 no WTI, 8 no BTC, 15 no ETH. **O US100 não tem nenhuma aprovada**, então não há o que filtrar lá (o QQQUSDT da Binance só tem funding e OI desde abr/2026 e os candles do US100 acabam em ago/2026).
- Funding e OI da Binance (`data.binance.vision`, a API e a Bybit estão bloqueadas daqui): BTC/ETH com funding desde jan/2020 e OI de 5 em 5 min desde dez/2021. Ouro (XAUUSDT) só desde dez/2025 e petróleo (CLUSDT) desde abr/2026.
- A VPS da Lighter tem OI e funding só desde ~25/09/2026, e os candles dos backtests acabam em 30/09 (cripto e WTI) e 04/10 (ouro): **sobreposição de poucos dias**, então não deu para usar. Os dados da Lighter só serviriam num teste para frente.

**Amostra:** BTC e ETH têm 4 a 6 anos (milhares de trades). Ouro tem ~10 meses e WTI ~6 meses, com 5 a 125 trades por estratégia: nesses dois o teste é praticamente sem poder.

## Filtros (só dados anteriores à entrada)

- `fund_p`: percentil do último funding na janela de 365 dias, virado para o lado do trade (1 = o mais caro para quem entra). Pula se > 0,8 ou > 0,9.
- `oi_p`: percentil da variação de OI em 24h na janela de 90 dias. Pula se > 0,8 ou > 0,9.
- `oi_dir`: variação de OI 24h × sinal do preço 24h × lado (OI entrando a favor do mesmo lado do trade, entrada tardia). Pula o quintil de cima.
- `comb`: `fund_p` > 0,8 **e** `oi_p` > 0,8.

Placebo: 2.000 exclusões aleatórias do mesmo número de trades, no mesmo período com dados. Métrica: soma de log(1 + ret) dos trades.

## Resultado

| Filtro | Estratégias | Melhoram | p < 0,05 | Ganho log total | Placebo |
|---|---:|---:|---:|---:|---:|
| funding > p80 | 30 | 6 | 3 | −16,6 | −18,9 |
| funding > p90 | 29 | 4 | 0 | −11,5 | −11,1 |
| ΔOI 24h > p80 | 31 | 10 | 2 | −12,1 | −7,8 |
| ΔOI 24h > p90 | 29 | 6 | 2 | −6,4 | −3,5 |
| OI direcional > p80 | 31 | 11 | 2 | −12,9 | −7,8 |
| funding e OI > p80 | 29 | 13 | 1 | −0,5 | −1,6 |

- Cortar trades de estratégias com edge positivo quase sempre reduz o lucro total; a pergunta é se o filtro corta melhor que o acaso. **Funding:** igual ao acaso (p médio 0,42 e 0,50). **OI:** pior que o acaso, principalmente no ETH (−9,7 contra −5,3 do placebo; trades pulados +0,30% contra +0,15% dos mantidos).
- 10 dos 178 testes deram p < 0,05, o que é o esperado por sorte (~9).
- O que pareceu bom ficou no WTI (funding > p80: 3 de 4 melhoram, trades pulados −0,5% contra +1,1%), mas são 43 trades pulados em 6 meses. Não dá para separar de ruído.
- Reduzir para meia posição em vez de pular dá o meio do caminho (coluna `log_meia` no CSV), sem mudar a conclusão.

## Próximo passo possível

Só faz sentido revisitar com o histórico da Lighter acumulado na VPS (o funding de XAU/WTI/US100 lá é bem diferente do da Binance), daqui a uns 6 meses. Não recomendo colocar nenhum desses filtros na carteira de paper agora.

Scripts em `scripts/filtro_oi_funding/`: `trades.py` gera os trades, `parse_binance.py` junta os zips da Binance, `filtro.py` roda filtros e placebo. Saídas em `results/filtro_oi_funding/` (`filtro.txt`, `filtro.csv`).
