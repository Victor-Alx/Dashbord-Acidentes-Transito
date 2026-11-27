import pandas as pd
import streamlit as st

from src import indicadores as ind, insights as ins
from src.filtros import contexto
from src.utils import aviso_sem_dados, cabecalho, cartao_insight, csv_bytes, fmt_dec, fmt_pct, nota_metodologica

ctx = contexto()
df = ctx["df"]
cabecalho("Inteligência estratégica",
          "Dos números à decisão: problemas, evidências, regiões prioritárias e ações possíveis — recalculados a cada filtro.",
          ctx, "🧭")
if df.empty:
    aviso_sem_dados()
    st.stop()

# ------------------------------------------------------------ problema central (calculado nos dados)
pc = ins.problema_central(df)
st.markdown("### Problema identificado nos dados: gravidade concentrada em poucos cenários")
if pc:
    a, b, c = st.columns(3)
    a.metric("Colisão frontal + atropelamento de pessoa",
             f"{fmt_pct(pc['frontal_atropelamento']['pct_acidentes'])} dos acidentes",
             f"{fmt_pct(pc['frontal_atropelamento']['pct_mortos'])} dos mortos", delta_color="off",
             help="Parcela dos acidentes e dos mortos nesses dois tipos.")
    b.metric("Pista simples em área rural",
             f"{fmt_pct(pc['pista_simples_rural']['pct_acidentes'])} dos acidentes",
             f"{fmt_pct(pc['pista_simples_rural']['pct_mortos'])} dos mortos", delta_color="off")
    c.metric("…e à noite/madrugada (anoitecer, noite, amanhecer)",
             f"{fmt_pct(pc['pista_simples_rural_noite']['pct_acidentes'])} dos acidentes",
             f"{fmt_pct(pc['pista_simples_rural_noite']['pct_mortos'])} dos mortos", delta_color="off")
    st.markdown(
        f"Esses cenários têm **{fmt_dec(pc['mortos_100_frontal_atrop'])}** e **{fmt_dec(pc['mortos_100_ps_rural_noite'])}** "
        f"mortos por 100 acidentes, contra **{fmt_dec(pc['mortos_100_geral'])}** na seleção como um todo. "
        "Ou seja: pouca frequência, muita gravidade.")
    st.caption("Hipóteses escolhidas **depois** da exploração dos dados (comparação de causas, tipos, horários, pistas e UFs). "
               + ins.AVISO_ASSOCIACAO)

# ------------------------------------------------------------ insights
st.markdown("### Problemas, evidências e ações")
lista = ins.gerar_insights(df)
cols = st.columns(2)
for i, it in enumerate(lista):
    with cols[i % 2]:
        cartao_insight(it["titulo"], it["evidencia"], it["acao"], it["eixo"], it["tom"])
        st.caption(f"Indicador: {it['indicador']}")

# ------------------------------------------------------------ prioridades
st.markdown("### Regiões prioritárias para investigação")
minimo = st.slider("Mínimo de acidentes por item", 10, 500, 100)
t1, t2, t3 = st.tabs(["Estados", "Rodovias", "Trechos (km)"])
CFG = {"acidentes": "Acidentes", "mortos": "Mortos", "mortos_100": st.column_config.NumberColumn("Mortos/100", format="%.1f"),
       "pontos": "Severidade (pts)", "prioridade": "Prioridade"}
with t1:
    uf = ind.com_prioridade(ind.agrupar(df, "uf", "pontos"))
    uf = uf[uf["acidentes"] >= minimo]
    st.dataframe(uf[["uf", "acidentes", "mortos", "mortos_100", "pontos", "prioridade"]], use_container_width=True,
                 hide_index=True, column_config={"uf": "UF", **CFG})
with t2:
    rod = ind.com_prioridade(ind.agrupar(df, "rodovia_uf", "pontos"))
    rod = rod[rod["acidentes"] >= minimo]
    st.dataframe(rod.head(30)[["rodovia_uf", "acidentes", "mortos", "mortos_100", "pontos", "prioridade"]],
                 use_container_width=True, hide_index=True, column_config={"rodovia_uf": "Rodovia · UF", **CFG})
with t3:
    janela = st.select_slider("Janela de quilômetros", [5, 10, 20], value=10)
    tr = ind.trechos_criticos(df, janela, max(10, minimo // 5))
    if tr.empty:
        st.info("Nenhum trecho atinge o mínimo de acidentes.")
    else:
        st.dataframe(tr.head(30)[["trecho", "acidentes", "mortos", "mortos_100", "pontos", "prioridade"]],
                     use_container_width=True, hide_index=True, column_config={"trecho": "Trecho", **CFG})
        st.download_button("⬇️ Exportar trechos críticos (CSV)", csv_bytes(tr), "trechos_criticos.csv", "text/csv")
nota_metodologica("Prioridade é relativa à lista exibida (P90/P75 da severidade). Indica onde investigar primeiro; "
                  "não diz por que o trecho é crítico. km=0 e km nulo podem ser erro de registro.")

# ------------------------------------------------------------ intervenções e limitações
st.markdown("### Plano de intervenções sugerido")
if lista:
    plano = pd.DataFrame(lista)[["eixo", "acao", "titulo", "indicador"]].rename(
        columns={"eixo": "Frente", "acao": "Intervenção", "titulo": "Evidência (resumo)", "indicador": "Indicador"})
    st.dataframe(plano, use_container_width=True, hide_index=True)
with st.expander("Limitações da análise"):
    st.markdown(
        "- Sem dados de **fluxo de veículos**: não calculamos risco por exposição.\n"
        "- “Outras” concentra ~1/4 das causas: limita ações direcionadas.\n"
        "- Dados de **um ano (2016)**: sem tendência nem previsão.\n"
        "- Gravidade depende da classificação feita no registro policial.\n"
        "- Associação ≠ causalidade; as ações são hipóteses a validar com especialistas.")
