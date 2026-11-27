import pandas as pd
import streamlit as st

from src import graficos as gf, indicadores as ind, insights as ins
from src.filtros import contexto
from src.utils import CORES, NOME_UF, cabecalho, csv_bytes, fmt_dec, fmt_int, fmt_pct, nota_metodologica, render_kpis

ctx = contexto()
base = ctx["df_total"]  # o MVP tem consulta própria, sobre a base completa
cabecalho("ViaSegura — apoio à segurança rodoviária (MVP)",
          "Consulte um estado, município ou rodovia e veja trechos críticos, causas predominantes e ações sugeridas.",
          None, "🛣️")
st.markdown("<div class='aviso-proto'><b>Protótipo acadêmico</b> baseado em dados históricos de 2016 da PRF. "
            "Não emite alertas nem informa risco em tempo real.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------ consulta
c1, c2, c3 = st.columns(3)
uf = c1.selectbox("Estado", ["Todo o Brasil"] + sorted(NOME_UF), format_func=lambda u: u if u == "Todo o Brasil" else f"{u} · {NOME_UF[u]}")
d1 = base if uf == "Todo o Brasil" else base[base["uf"] == uf]
mun = c2.selectbox("Município", ["Todos"] + sorted(d1["municipio"].unique()))
d2 = d1 if mun == "Todos" else d1[d1["municipio"] == mun]
rod = c3.selectbox("Rodovia", ["Todas"] + sorted(d2["rodovia"].unique()))
sub = d2 if rod == "Todas" else d2[d2["rodovia"] == rod]
local = " · ".join(p for p in [None if uf == "Todo o Brasil" else uf, None if mun == "Todos" else mun,
                              None if rod == "Todas" else rod] if p) or "Brasil"
if sub.empty:
    st.info("Nenhum acidente registrado para esta combinação em 2016.")
    st.stop()

k = ind.calcular_kpis(sub)
render_kpis([
    ("Acidentes", fmt_int(k["acidentes"]), "Ocorrências em 2016", "principal"),
    ("Mortos", fmt_int(k["mortos"]), "Óbitos", "grave"),
    ("Feridos graves", fmt_int(k["feridos_graves"]), "Lesões graves", "atencao"),
    ("% acidentes fatais", fmt_pct(k["pct_fatais"]), "Fatais ÷ acidentes", "grave"),
    ("Mortos / 100 acidentes", fmt_dec(k["mortos_100"]), "Letalidade média", "grave"),
])
nota_metodologica(f"Recorte: {local}. Comparação de referência — Brasil: {fmt_dec(base['mortos'].sum() / len(base) * 100)} mortos por 100 acidentes.")

aba1, aba2, aba3, aba4 = st.tabs(["📍 Trechos críticos", "🎯 Causas e horários", "💡 Recomendações", "📄 Relatório do gestor"])
with aba1:
    a, b = st.columns(2)
    janela = a.select_slider("Janela de quilômetros", [5, 10, 20], value=10, key="vs_janela")
    minimo = b.slider("Mínimo de acidentes por trecho", 5, 200, 20, key="vs_min")
    trechos = ind.trechos_criticos(sub, janela, minimo)
    if trechos.empty:
        st.info("Nenhum trecho atinge o mínimo de acidentes. Reduza o mínimo ou amplie o recorte.")
    else:
        top = trechos.head(15)
        st.plotly_chart(gf.barras_h(top, "trecho", "pontos", "Trechos com maior severidade acumulada", "Severidade (pts)",
                                    cor=CORES["grave"], altura=max(300, 30 * len(top) + 90)), use_container_width=True)
        st.dataframe(trechos[["trecho", "acidentes", "mortos", "feridos_graves", "mortos_100", "pontos", "prioridade"]],
                     use_container_width=True, hide_index=True, column_config={
                         "trecho": "Trecho", "acidentes": "Acidentes", "mortos": "Mortos", "feridos_graves": "Feridos graves",
                         "mortos_100": st.column_config.NumberColumn("Mortos/100", format="%.1f"),
                         "pontos": "Severidade (pts)", "prioridade": "Prioridade"})
        nota_metodologica("Concentração histórica de 2016: indica onde investigar, não prevê onde ocorrerá o próximo acidente.")
with aba2:
    a, b = st.columns(2)
    with a:
        st.plotly_chart(gf.barras_h(ind.agrupar(sub, "causa_acidente"), "causa_acidente", "acidentes",
                                    "Causas predominantes", "Acidentes", limite=8), use_container_width=True)
    with b:
        h = ind.serie_hora(sub)
        st.plotly_chart(gf.colunas(h.assign(hora=h["hora"].astype(int).map(lambda x: f"{x:02d}h")), "hora", "acidentes",
                                   "Horários de maior ocorrência", "Acidentes"), use_container_width=True)
    dias = ind.agrupar(sub, "dia_semana")
    st.plotly_chart(gf.barras_h(dias.sort_values("mortos_100", ascending=False), "dia_semana", "mortos_100",
                                "Gravidade por dia da semana (mortos/100 acidentes)", "Mortos/100", casas=1, cor=CORES["grave"]),
                    use_container_width=True)
with aba3:
    recs = ins.recomendacoes_por_causa(sub, 4)
    for causa, eixo, acao in recs:
        st.markdown(f"**{causa}** — _{eixo}_  \n{acao}")
    extra = [i for i in ins.gerar_insights(sub) if i["tom"] == "grave"][:2]
    if extra:
        st.markdown("**Fatores de gravidade neste recorte**")
        for i in extra:
            st.markdown(f"- {i['titulo']}: {i['evidencia']}")
    st.caption(ins.AVISO_ASSOCIACAO)
with aba4:
    trechos_rel = ind.trechos_criticos(sub, 10, 10)
    linhas = [f"# Relatório ViaSegura — {local}", "",
              "_Protótipo acadêmico · dados históricos PRF 2016 · sem informações em tempo real._", "",
              "## Resumo", f"- Acidentes: {fmt_int(k['acidentes'])}", f"- Mortos: {fmt_int(k['mortos'])}",
              f"- Feridos graves: {fmt_int(k['feridos_graves'])}", f"- Acidentes fatais: {fmt_int(k['acidentes_fatais'])} ({fmt_pct(k['pct_fatais'])})",
              f"- Mortos por 100 acidentes: {fmt_dec(k['mortos_100'])}", f"- Principal causa registrada: {k['principal_causa']}",
              f"- Principal causa específica: {k['principal_causa_especifica'] or '—'}", "", "## Trechos de atenção (janelas de 10 km, mín. 10 acidentes)"]
    if trechos_rel.empty:
        linhas.append("- Nenhum trecho atinge o mínimo de acidentes.")
    else:
        linhas += [f"- {r.trecho}: {fmt_int(r.acidentes)} acidentes, {fmt_int(r.mortos)} mortos, {r.prioridade}" for r in trechos_rel.head(10).itertuples()]
    linhas += ["", "## Recomendações"] + [f"- **{c}** ({e}): {a}" for c, e, a in ins.recomendacoes_por_causa(sub, 4)]
    linhas += ["", "## Limitações", f"- {ins.AVISO_ASSOCIACAO}", "- Sem dados de fluxo de veículos: números absolutos não são taxa de risco."]
    texto = "\n".join(linhas)
    st.markdown(texto)
    d1_, d2_ = st.columns(2)
    d1_.download_button("⬇️ Baixar relatório (.md)", texto.encode("utf-8"), "relatorio_viasegura.md", "text/markdown")
    if not trechos_rel.empty:
        d2_.download_button("⬇️ Baixar trechos (.csv)", csv_bytes(trechos_rel), "trechos_viasegura.csv", "text/csv")
