# Roteiro de apresentação (≈10 min)

1. **Dimensão (1 min)** — Visão geral: acidentes, mortos, mortes por dia. Regra dos 5 segundos.
2. **Onde (1,5)** — Geográfica: troque a métrica de “Acidentes” para “Mortos por 100”: o ranking muda (MG × MA).
3. **Quando (1,5)** — Temporal: pico de acidentes às 18h × maior letalidade de madrugada; fim de semana.
4. **Fatores (1,5)** — Causas: “Outras” (limitação); cruzamento tipo de pista × tipo de acidente.
5. **Consequências (1)** — Gravidade: frequência × gravidade (quadrantes).
6. **Problema e ações (2)** — Inteligência: colisão frontal/atropelamento + pista simples rural noturna; plano de intervenções.
7. **MVP (1,5)** — ViaSegura: escolha UF/município/rodovia → trechos críticos → baixar relatório.
8. **Engenharia (1)** — Qualidade: Medalhão, verificações, dicionários, MySQL × CSV.

## Perguntas prováveis
- **Por que Streamlit?** Dashboards interativos só em Python, sem front-end separado; filtros e cache nativos.
- **Qual a função do Pandas?** Ler, limpar, agrupar e calcular todos os indicadores (`groupby`, `merge`, `pivot_table`).
- **Como os dados foram tratados?** Medalhão; tipos/datas/categorias padronizados; nenhuma exclusão arbitrária; suspeitos sinalizados (`alerta_*`) e rastreáveis (`linha_origem`).
- **Como os KPIs foram calculados?** Em `src/indicadores.py`, uma única vez, sobre os dados filtrados; fórmulas no dicionário de indicadores.
- **Como garantir confiabilidade?** Verificações automáticas, testes Pytest (somas das agregações = total; fatal = classificação), mínimo de acidentes em taxas.
- **Por que esses gráficos?** Barras para ranking, linha para tendência, heatmap para hora×dia, dispersão para frequência×gravidade.
- **Qual o problema?** Gravidade concentrada em colisões frontais/atropelamentos e pista simples rural, à noite.
- **Como o MVP ajuda?** Mostra trechos críticos e ações por local e gera relatório ao gestor.
- **Limitações?** Um ano, sem fluxo de veículos, “Outras”, associação ≠ causalidade, sem tempo real.
- **Por que MySQL se há CSV?** Persistência, consultas e integridade; o CSV é contingência para a apresentação.
