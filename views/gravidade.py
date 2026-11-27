import streamlit as st

from src import graficos as gf, indicadores as ind
from src.filtros import contexto
from src.utils import CORES, DIAS_SEMANA, aviso_sem_dados, cabecalho, csv_bytes, fmt_dec, fmt_int, fmt_pct, nota_metodologica, render_kpis

ctx = contexto()
df = ctx["df"]
cabecalho("Gravidade e impacto humano",
          "Frequência não é gravidade: este painel mostra onde, quando e por que os acidentes deixam mais vítimas.",
          ctx, "🚑")
if df.empty:
    aviso_sem_dados()
    st.stop()

k = ind.calcular_kpis(df)
render_kpis([
    ("Acidentes fatais", fmt_int(k["acidentes_fatais"]), "Acidentes com ao menos 1 morto", "grave"),
    ("Mortos", fmt_int(k["mortos"]), "Total de óbitos", "grave"),
    ("Feridos graves", fmt_int(k["feridos_graves"]), "Lesões graves", "atencao"),
    ("Feridos leves", fmt_int(k["feridos_leves"]), "Lesões leves", "info"),
    ("% acidentes fatais", fmt_pct(k["pct_fatais"]), "Fatais ÷ acidentes", "grave"),
    ("Mortos / 100 acidentes", fmt_dec(k["mortos_100"]), "Letalidade média", "grave"),
])
rotulo = st.selectbox("Indicador de gravidade", [m for m in ind.METRICAS if m not in ("Acidentes",)], index=2)
metrica = ind.METRICAS[rotulo]
casas = ind.METRICAS_CASAS[metrica]
minimo = st.slider("Mínimo de acidentes por item (evita distorção por amostras pequenas)", 1, 300, 50)

DIM = {"Estado": ("uf", "uf"), "Rodovia": ("rodovia_uf", "rodovia_uf"), "Causa": ("causa_acidente", "causa_acidente"),
       "Fase do dia": ("fase_dia", "fase_dia"), "Dia da semana": ("dia_semana", "dia_semana"),
       "Tipo de acidente": ("tipo_acidente", "tipo_acidente")}
abas = st.tabs(list(DIM))
for aba, (nome, (coluna, rot)) in zip(abas, DIM.items()):
    with aba:
        tab = ind.agrupar(df, coluna)
        if coluna == "dia_semana":
            tab = tab.set_index(coluna).reindex(DIAS_SEMANA).dropna(subset=["acidentes"]).reset_index()
        tab = tab[tab["acidentes"] >= minimo]
        if tab.empty:
            st.info("Nenhum item atinge o mínimo de acidentes escolhido.")
            continue
        ordenada = tab if coluna == "dia_semana" else tab.sort_values(metrica, ascending=False)
        a, b = st.columns([3, 2])
        with a:
            st.plotly_chart(gf.barras_h(ordenada, coluna, metrica, f"{nome}: {rotulo}", rotulo, casas=casas,
                                        cor=CORES["grave"], limite=15), use_container_width=True)
        with b:
            if len(tab) >= 4:
                st.plotly_chart(gf.dispersao(tab, "acidentes", "mortos_100", coluna, titulo="Frequência × gravidade",
                                             xlabel="Acidentes", ylabel="Mortos por 100 acidentes", altura=380),
                                use_container_width=True)
        st.dataframe(ind.com_prioridade(ordenada)[[coluna, "acidentes", "mortos", "feridos_graves", "pct_fatais",
                                                  "mortos_100", "graves_100", "pontos", "prioridade"]],
                     use_container_width=True, hide_index=True, column_config={
                         coluna: nome, "acidentes": "Acidentes", "mortos": "Mortos", "feridos_graves": "Feridos graves",
                         "pct_fatais": st.column_config.NumberColumn("% fatais", format="%.1f"),
                         "mortos_100": st.column_config.NumberColumn("Mortos/100", format="%.1f"),
                         "graves_100": st.column_config.NumberColumn("Graves/100", format="%.1f"),
                         "pontos": "Severidade (pts)", "prioridade": "Prioridade"})
        st.download_button("⬇️ Exportar CSV", csv_bytes(ordenada), f"gravidade_{coluna}.csv", "text/csv", key=f"dl_{coluna}")
nota_metodologica("Severidade (pts) = 13×mortos + 4×feridos graves + 1×feridos leves. Prioridade: Alta ≥ P90, Atenção P75–P90 "
                  "dentro da lista exibida. Pesos são decisão do grupo, não norma oficial.")
