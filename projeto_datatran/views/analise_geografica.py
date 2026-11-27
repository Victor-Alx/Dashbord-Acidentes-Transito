import streamlit as st

from src import graficos as gf, indicadores as ind, mapas
from src.filtros import contexto
from src.utils import CORES, NOME_UF, aviso_sem_dados, cabecalho, csv_bytes, nota_metodologica

ctx = contexto()
df = ctx["df"]
cabecalho("Análise geográfica",
          "Onde os acidentes acontecem — e onde são mais graves: volume e gravidade apontam para lugares diferentes.",
          ctx, "🗺️")
if df.empty:
    aviso_sem_dados()
    st.stop()

rotulo = st.radio("Métrica exibida no mapa e nos rankings", list(ind.METRICAS), horizontal=True,
                  key="geo_metrica")
metrica, casas = ind.METRICAS[rotulo], ind.METRICAS_CASAS[ind.METRICAS[rotulo]]
por_uf = ind.agrupar(df, "uf")

col_mapa, col_rank = st.columns([3, 2])
with col_mapa:
    fig, tabela_mapa, coropletico = mapas.mapa_uf(por_uf, metrica, rotulo, f"{rotulo} por estado", casas=casas)
    evento = st.plotly_chart(fig, use_container_width=True, on_select="rerun", selection_mode="points",
                             key="geo_mapa")
    if not coropletico:
        nota_metodologica("Malha do IBGE indisponível (sem arquivo/Internet): exibindo mapa em grade por UF. "
                          "Rode `python scripts/baixar_geojson.py` para ativar o mapa coroplético.")
    nota_metodologica("A base não tem latitude/longitude; o mapa usa agregação por UF. "
                      "Clique em um ou mais estados para focar os rankings abaixo.")
with col_rank:
    ordenado = por_uf.sort_values(metrica, ascending=False)
    st.plotly_chart(gf.barras_h(ordenado, "uf", metrica, f"Ranking de UFs · {rotulo}", rotulo, casas=casas,
                                limite=12), use_container_width=True)

selecionadas = mapas.ufs_selecionadas(evento, tabela_mapa)
comparar = st.multiselect("Comparar estados", sorted(NOME_UF), default=selecionadas, key="geo_comparar",
                          format_func=lambda u: f"{u} · {NOME_UF[u]}")
foco = comparar or selecionadas
df_foco = df[df["uf"].isin(foco)] if foco else df
st.markdown(f"#### Municípios e rodovias — {', '.join(foco) if foco else 'todas as UFs da seleção'}")
minimo = st.slider("Mínimo de acidentes para entrar no ranking de gravidade", 1, 300, 30,
                   help="Evita que municípios/rodovias com poucos acidentes distorçam taxas.")

aba_m, aba_r, aba_c = st.tabs(["🏙️ Municípios", "🛣️ Rodovias", "⚖️ Comparação entre UFs"])
with aba_m:
    mun = ind.com_prioridade(ind.agrupar(df_foco, "municipio_uf", "pontos"))
    mun = mun[mun["acidentes"] >= minimo] if metrica not in ("acidentes", "mortos", "acidentes_fatais") else mun
    st.plotly_chart(gf.barras_h(mun.sort_values(metrica, ascending=False), "municipio_uf", metrica,
                                f"Top 15 municípios · {rotulo}", rotulo, casas=casas, limite=15), use_container_width=True)
    st.dataframe(mun[["municipio_uf", "acidentes", "mortos", "feridos_graves", "mortos_100", "pontos", "prioridade"]],
                 use_container_width=True, hide_index=True, column_config={
                     "municipio_uf": "Município", "acidentes": "Acidentes", "mortos": "Mortos",
                     "feridos_graves": "Feridos graves", "mortos_100": st.column_config.NumberColumn("Mortos/100", format="%.1f"),
                     "pontos": "Severidade (pts)", "prioridade": "Prioridade"})
    st.download_button("⬇️ Exportar CSV", csv_bytes(mun), "municipios.csv", "text/csv", key="dl_mun")
with aba_r:
    separar = st.checkbox("Separar cada rodovia por UF", value=True,
                          help="BR-101, por exemplo, atravessa vários estados.")
    rod = ind.com_prioridade(ind.agrupar(df_foco, "rodovia_uf" if separar else "rodovia", "pontos"))
    chave = "rodovia_uf" if separar else "rodovia"
    rod = rod[rod["acidentes"] >= minimo] if metrica not in ("acidentes", "mortos", "acidentes_fatais") else rod
    st.plotly_chart(gf.barras_h(rod.sort_values(metrica, ascending=False), chave, metrica,
                                f"Top 15 rodovias · {rotulo}", rotulo, casas=casas, limite=15), use_container_width=True)
    st.dataframe(rod[[chave, "acidentes", "mortos", "feridos_graves", "mortos_100", "pontos", "prioridade"]],
                 use_container_width=True, hide_index=True, column_config={
                     chave: "Rodovia", "acidentes": "Acidentes", "mortos": "Mortos", "feridos_graves": "Feridos graves",
                     "mortos_100": st.column_config.NumberColumn("Mortos/100", format="%.1f"),
                     "pontos": "Severidade (pts)", "prioridade": "Prioridade"})
    st.download_button("⬇️ Exportar CSV", csv_bytes(rod), "rodovias.csv", "text/csv", key="dl_rod")
with aba_c:
    if len(foco) < 2:
        st.info("Selecione 2 ou mais estados no mapa ou no campo “Comparar estados”.")
    else:
        comp = ind.agrupar(df[df["uf"].isin(foco)], "uf").sort_values("uf")
        st.plotly_chart(gf.barras_agrupadas(comp, "uf", [("mortos_100", "Mortos por 100 acidentes", CORES["grave"]),
                                                        ("graves_100", "Feridos graves por 100 acidentes", CORES["atencao"])],
                                            "Gravidade proporcional"), use_container_width=True)
        st.dataframe(comp[["uf", "acidentes", "mortos", "pct_fatais", "mortos_100", "graves_100"]],
                     use_container_width=True, hide_index=True)
