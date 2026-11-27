import pandas as pd
import streamlit as st

from src import graficos as gf, indicadores as ind
from src.filtros import contexto
from src.utils import CORES, aviso_sem_dados, cabecalho, fmt_pct, nota_metodologica

ctx = contexto()
df = ctx["df"]
cabecalho("Causas e fatores associados",
          "Quais circunstâncias aparecem com mais frequência e com mais gravidade — associação, não causalidade.",
          ctx, "🔎")
if df.empty:
    aviso_sem_dados()
    st.stop()

DIMENSOES = {"Causa do acidente": "causa_acidente", "Tipo de acidente": "tipo_acidente",
             "Condição meteorológica": "condicao_metereologica", "Tipo de pista": "tipo_pista",
             "Traçado da via": "tracado_via", "Sentido da via": "sentido_via", "Uso do solo": "uso_solo",
             "Fase do dia": "fase_dia", "Classificação": "classificacao_acidente"}

causas = ind.agrupar(df, "causa_acidente")
c1, c2 = st.columns([3, 2])
with c1:
    st.plotly_chart(gf.barras_h(causas, "causa_acidente", "acidentes", "Ranking de causas registradas", "Acidentes"),
                    use_container_width=True)
with c2:
    p_outras = causas.loc[causas["causa_acidente"] == "Outras", "acidentes"].sum() / len(df) * 100
    st.warning(f"**Limitação:** {fmt_pct(p_outras)} dos acidentes estão em “Outras” (barra cinza). "
               "Qualquer conclusão sobre causas considera apenas o que foi especificado.", icon="⚠️")
    st.plotly_chart(gf.dispersao(causas, "acidentes", "mortos_100", "causa_acidente",
                                 titulo="Frequência × gravidade por causa", xlabel="Acidentes",
                                 ylabel="Mortos por 100 acidentes", altura=380), use_container_width=True)
    nota_metodologica("Tamanho da bolha = mortos. Linhas tracejadas = medianas. Canto superior direito: frequente e grave.")

st.markdown("#### Explore uma dimensão")
escolha = st.selectbox("Dimensão", list(DIMENSOES), index=1)
coluna = DIMENSOES[escolha]
tab = ind.agrupar(df, coluna)
a, b = st.columns(2)
with a:
    st.plotly_chart(gf.barras_h(tab, coluna, "acidentes", f"{escolha}: acidentes", "Acidentes"), use_container_width=True)
with b:
    t2 = tab[tab["acidentes"] >= 30].sort_values("mortos_100", ascending=False)
    st.plotly_chart(gf.barras_h(t2, coluna, "mortos_100", f"{escolha}: mortos por 100 acidentes", "Mortos/100",
                                casas=1, cor=CORES["grave"]), use_container_width=True)
nota_metodologica("Categorias com menos de 30 acidentes não entram no gráfico de gravidade (amostra pequena).")

st.markdown("#### Cruzamento entre duas variáveis")
x1, x2, x3 = st.columns(3)
linha_ = x1.selectbox("Linhas", list(DIMENSOES), index=1, key="cz_linha")
col_ = x2.selectbox("Colunas", list(DIMENSOES), index=3, key="cz_col")
medida = x3.selectbox("Medida", ["Mortos por 100 acidentes", "Acidentes", "% de acidentes fatais"], key="cz_med")
if linha_ == col_:
    st.info("Escolha variáveis diferentes para o cruzamento.")
else:
    tab2 = ind.agrupar(df, [DIMENSOES[linha_], DIMENSOES[col_]])
    valor = {"Mortos por 100 acidentes": "mortos_100", "Acidentes": "acidentes", "% de acidentes fatais": "pct_fatais"}[medida]
    minimo = 1 if valor == "acidentes" else st.slider("Mínimo de acidentes por célula", 1, 200, 30, key="cz_min")
    tab2 = tab2[tab2["acidentes"] >= minimo]
    piv = tab2.pivot(index=DIMENSOES[linha_], columns=DIMENSOES[col_], values=valor)
    if piv.empty:
        st.info("Nenhuma combinação atinge o mínimo de acidentes escolhido.")
    else:
        st.plotly_chart(gf.heatmap_cruzamento(piv, f"{medida}: {linha_} × {col_}", medida,
                                              altura=max(300, 40 * len(piv) + 120), casas=0 if valor == "acidentes" else 1),
                        use_container_width=True)
