import streamlit as st

from src import graficos as gf, indicadores as ind
from src.filtros import contexto
from src.utils import CORES, DIAS_SEMANA, aviso_sem_dados, cabecalho, fmt_dec, nota_metodologica

ctx = contexto()
df = ctx["df"]
cabecalho("Análise temporal",
          "Quando os acidentes acontecem: o risco não se distribui igualmente ao longo do dia e da semana.",
          ctx, "🕒")
if df.empty:
    aviso_sem_dados()
    st.stop()

c1, c2 = st.columns(2)
with c1:
    mensal = ind.serie_mensal(df)
    st.plotly_chart(gf.colunas(mensal, "mes_nome", "acidentes", "Acidentes por mês", "Acidentes"), use_container_width=True)
with c2:
    dias = ind.agrupar(df, "dia_semana").set_index("dia_semana").reindex(DIAS_SEMANA).fillna(0).reset_index()
    st.plotly_chart(gf.colunas(dias, "dia_semana", "acidentes", "Acidentes por dia da semana", "Acidentes"), use_container_width=True)

horas = ind.serie_hora(df)
metrica = st.radio("Horário: o que comparar?", ["Acidentes", "Mortos", "Mortos por 100 acidentes"], horizontal=True)
col = {"Acidentes": "acidentes", "Mortos": "mortos", "Mortos por 100 acidentes": "mortos_100"}[metrica]
st.plotly_chart(gf.colunas(horas.assign(hora=horas["hora"].astype(int).map(lambda h: f"{h:02d}h")), "hora", col,
                           f"{metrica} por horário", metrica, casas=0 if col != "mortos_100" else 1,
                           cor=CORES["grave"] if col != "acidentes" else CORES["principal"], altura=360), use_container_width=True)
nota_metodologica("Frequência e gravidade têm picos em horas diferentes: compare “Acidentes” com “Mortos por 100 acidentes”. "
                  "Horas com poucos acidentes podem oscilar bastante.")

c3, c4 = st.columns(2)
with c3:
    fases = ind.agrupar(df, "fase_dia")
    st.plotly_chart(gf.barras_agrupadas(fases, "fase_dia", [("mortos_100", "Mortos por 100 acidentes", CORES["grave"]),
                                                           ("pct_fatais", "% de acidentes fatais", CORES["atencao"])],
                                        "Gravidade por fase do dia"), use_container_width=True)
with c4:
    tipo = ind.media_diaria_por_tipo_dia(df)
    st.plotly_chart(gf.colunas(tipo, "tipo_dia", "media_diaria", "Média diária: dias úteis × fim de semana",
                               "Acidentes por dia", casas=1, cor=CORES["info"]), use_container_width=True)
    nota_metodologica("Comparação por média diária (há 5 dias úteis para 2 de fim de semana).")

c5, c6 = st.columns(2)
with c5:
    st.plotly_chart(gf.linha(mensal, "mes_nome", [("mortos", "Mortos", CORES["grave"]),
                                                 ("acidentes_fatais", "Acidentes fatais", CORES["atencao"])],
                             "Evolução mensal dos acidentes fatais e dos mortos"), use_container_width=True)
with c6:
    visao = st.radio("Heatmap", ["Acidentes", "Mortos"], horizontal=True, key="heat_tipo")
    st.plotly_chart(gf.heatmap(ind.matriz_hora_dia(df, "mortos" if visao == "Mortos" else "acidentes"),
                               f"{visao}: dia da semana × horário", visao,
                               escala=[[0, "#FFF5F5"], [1, CORES["grave"]]] if visao == "Mortos" else None),
                    use_container_width=True)

# períodos de maior concentração (descritivo — sem previsão)
top_h = horas.sort_values("acidentes", ascending=False).head(3)["hora"].astype(int)
st.info("**Períodos de maior concentração (histórico 2016):** horários com mais acidentes → "
        + ", ".join(f"{h:02d}h" for h in top_h) + ". Isto descreve o passado e não é uma previsão.", icon="📌")
