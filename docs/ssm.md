# Short Session Method (SSM) na abertura de NY — REPROVADA

Regra: range = barra 5m 09:30–09:35 ET; barra 5m fecha além da máx/mín E do lado certo do Session VWAP (reinicia 09:30)
→ entra no fechamento; stop no extremo oposto da barra de confirmação; alvo 0,5R fixo; máx. 1 long + 1 short/dia
(o 2º só depois do 1º fechar). Execução de stop/alvo checada em 1m (stop e alvo na mesma barra de 1m = stop).
Mesma janela de NY nos 5 ativos, 2017/2020→set/2026. Custo Lighter 2 pernas (0,35–1,2 bp/perna, conferido na VPS
no horário da abertura: custo de US$1k mediano 0,3–0,8 bp, picos 1,1–1,8 bp). Script: `scripts/study_ssm.py`.

| ativo | trades | acerto | risco mediano (bp) | R/trade sem custo | R/trade com custo | R/trade custo 2x | últimos 12m (acerto, R liq) |
|---|---|---|---|---|---|---|---|
| XAU | 2972 | 65,7% | 11,9 | -0,008 | -0,194 | -0,379 | 68,4%, -0,062 |
| US100 | 3232 | 67,5% | 19,8 | +0,018 | -0,153 | -0,323 | 71,9%, -0,058 |
| WTI | 3942 | 65,8% | 26,7 | -0,008 | -0,104 | -0,200 | 66,7%, -0,083 |
| BTC | 2824 | 68,8% | 31,2 | +0,035 | -0,049 | -0,134 | 68,5%, -0,007 |
| ETH | 2853 | 67,6% | 38,4 | +0,018 | -0,019 | -0,057 | 64,2%, -0,066 |

- A replicação bate com o vídeo: no US100 nos últimos 12 meses o acerto foi 71,9% (autor: 73%).
- Mas com alvo 0,5R o ponto de equilíbrio é 66,7% de acerto. Antes de custos o edge é ~0 (+0,02 a +0,035R no
  máximo); o stop fica a só 12–38 bp da entrada, então o custo de ida e volta come 0,04–0,2R por trade.
- Com custo, R médio é negativo nos 5 ativos, em todos os terços (exceto BTC T2 +0,006R) e no último ano.
- Não inclui slippage de stop, que pioraria ainda mais. O "lucro" do vídeo é anedótico e sem custos.

Veredito: reprovada nos 5 ativos. Não vale gastar grade de variações: o edge bruto é próximo de zero.
