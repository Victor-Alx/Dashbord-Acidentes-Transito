import streamlit as st

from src import graficos as gf, indicadores as ind, insights as ins, mapas
from src.filtros import contexto
from src.utils import (CORES, aviso_sem_dados, cabecalho, cartao_insight, fmt_dec, fmt_int, fmt_pct,
                       nota_metodologica, render_kpis)

ctx = contexto()
df, meta = ctx["df"], ctx["meta"]
cabecalho("Visão geral executiva",
          "A dimensão do problema em poucos segundos: quantos acidentes, quantas vítimas e onde concentrar a atenção.",
          ctx, "📊")
if df.empty:
    aviso_sem_dados()
    st.stop()

k = ind.calcular_kpis(df)
dias = max(meta["periodo_dias"], 1)
st.markdown(f"### {fmt_int(k['acidentes'])} acidentes, {fmt_int(k['mortos'])} mortos e "
            f"{fmt_int(k['feridos_graves'])} feridos graves — em média **{fmt_dec(k['mortos'] / dias)} mortes por dia** "
            f"no período ({meta['periodo']}).")

render_kpis([
    ("Acidentes", fmt_int(k["acidentes"]), "Ocorrências registradas pela PRF", "principal"),
    ("Mortos", fmt_int(k["mortos"]), "Soma de óbitos", "grave"),
    ("Feridos", fmt_int(k["feridos"]), "Feridos leves + graves", "info"),
    ("Feridos graves", fmt_int(k["feridos_graves"]), "Lesões graves", "atencao"),
    ("Feridos leves", fmt_int(k["feridos_leves"]), "Lesões leves", "info"),
    ("Pessoas envolvidas", fmt_int(k["pessoas"]), "Inclui ilesos e ignorados: envolvidas ≠ vítimas", "neutro"),
])
render_kpis([
    ("Veículos envolvidos", fmt_int(k["veiculos"]), "Soma de veículos nas ocorrências", "neutro"),
    ("Acidentes fatais", fmt_int(k["acidentes_fatais"]), "Acidentes com ao menos 1 morto", "grave"),
    ("% acidentes fatais", fmt_pct(k["pct_fatais"]), "Acidentes fatais ÷ acidentes", "grave"),
    ("Mortos / 100 acidentes", fmt_dec(k["mortos_100"]), "Letalidade média por acidente", "grave"),
    ("Feridos graves / 100", fmt_dec(k["graves_100"]), "Feridos graves por 100 acidentes", "atencao"),
    ("Principal causa", k["principal_causa"], "Causa com mais acidentes (veja também a causa específica)", "principal"),
    ("UF com mais acidentes", f"{k['uf_top']} · {fmt_int(k['uf_top_acidentes'])}", "Volume absoluto, não risco", "principal"),
])
nota_metodologica("Valores absolutos não são taxas de risco: a base não traz fluxo de veículos. "
                  "Para comparar gravidade, use os indicadores por 100 acidentes.")

# MEIO: tendência e distribuição geográfica
c1, c2 = st.columns([3, 2])
with c1:
    mensal = ind.serie_mensal(df)
    st.plotly_chart(gf.linha(mensal, "mes_nome", [("acidentes", "Acidentes", CORES["principal"]),
                                                 ("acidentes_fatais", "Acidentes fatais", CORES["grave"])],
                             "Evolução mensal de acidentes e de acidentes fatais"), use_container_width=True)
with c2:
    por_uf = ind.agrupar(df, "uf")
    fig, _, _ = mapas.mapa_uf(por_uf, "acidentes", "Acidentes", "Acidentes por estado", altura=340)
    st.plotly_chart(fig, use_container_width=True)

# BASE: rankings, resumo e recomendações
c3, c4 = st.columns(2)
with c3:
    st.plotly_chart(gf.barras_h(por_uf, "uf", "acidentes", "Ranking de estados (acidentes)", "Acidentes",
                                limite=10), use_container_width=True)
with c4:
    causas = ind.agrupar(df, "causa_acidente")
    st.plotly_chart(gf.barras_h(causas, "causa_acidente", "acidentes", "Principais causas registradas",
                                "Acidentes", limite=8), use_container_width=True)
    nota_metodologica("Barra cinza = categoria genérica (“Outras”): limita a análise de causas.")

st.markdown("#### O que os dados indicam")
lista = ins.gerar_insights(df)
colunas = st.columns(2)
for i, it in enumerate(lista[:4]):
    with colunas[i % 2]:
        cartao_insight(it["titulo"], it["evidencia"], it["acao"], it["eixo"], it["tom"])
st.caption(ins.AVISO_ASSOCIACAO + " Veja a página **Inteligência estratégica** para o detalhamento.")
