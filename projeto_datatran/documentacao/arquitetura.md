# Arquitetura

```
PRF datatran2016.csv → BRONZE → PRATA (CSV tratado) → MySQL (tabela acidentes) → app Streamlit
                                      └→ OURO (python -m src.etl): derivadas + agregações + relatório
                         CSV da prata = fallback automático se o MySQL estiver indisponível
```
- `src/config.py` — .env / variáveis / secrets (sem senha no código).
- `src/data_loader.py` — leitura MySQL (SQLAlchemy + PyMySQL) ou CSV; `normalizar()` é o ponto único de padronização; `st.cache_data`.
- `src/indicadores.py` — **todas** as regras de negócio (KPIs, agregações, severidade, prioridade, trechos).
- `src/filtros.py` — filtros em `st.session_state` (persistem entre páginas) + função pura `aplicar_filtros`.
- `src/graficos.py`, `src/mapas.py` — Plotly; mapa coroplético (malha IBGE) com fallback em grade.
- `src/insights.py` — textos gerados a partir dos dados; `src/validacao.py` — qualidade; `src/etl.py` — prata→ouro.
- `views/` — 8 páginas (`st.navigation` + `st.Page`), `app.py` — entrada, filtros e contexto.
- `database/` — `schema.sql` e `mysql_import.py`. `testes/` — Pytest.

Critérios: severidade = 13×mortos + 4×graves + 1×leves; prioridade = P90 (alta) / P75 (atenção) da severidade na lista exibida; rankings de taxa exigem mínimo de acidentes.
