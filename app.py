"""ViaSegura · Dashboard Inteligente de Segurança Rodoviária (PRF 2016) — ponto de entrada."""
import streamlit as st

from src import config
from src.data_loader import carregar_dados_cache
from src.filtros import renderizar_sidebar, resumo_filtros, selecao_atual
from src.utils import fmt_int, injetar_css

st.set_page_config(page_title="ViaSegura · Segurança Rodoviária", page_icon="🛣️", layout="wide",
                   initial_sidebar_state="expanded")
injetar_css()

paginas = [
    st.Page("views/visao_geral.py", title="Visão geral", icon="📊", default=True),
    st.Page("views/analise_geografica.py", title="Análise geográfica", icon="🗺️"),
    st.Page("views/analise_temporal.py", title="Análise temporal", icon="🕒"),
    st.Page("views/causas_fatores.py", title="Causas e fatores", icon="🔎"),
    st.Page("views/gravidade.py", title="Gravidade e impacto", icon="🚑"),
    st.Page("views/inteligencia.py", title="Inteligência estratégica", icon="🧭"),
    st.Page("views/qualidade_dados.py", title="Qualidade e engenharia", icon="🛠️"),
    st.Page("views/viasegura.py", title="MVP · ViaSegura", icon="🛣️"),
]
navegacao = st.navigation(paginas)

# containers: a ordem de criação define a posição na barra lateral (filtros acima, fonte abaixo)
topo = st.sidebar.container()
base = st.sidebar.container()

with base:
    st.divider()
    with st.expander("⚙️ Fonte dos dados"):
        fonte = st.selectbox("Origem", ["auto", "mysql", "csv"], key="fonte_dados",
                             format_func={"auto": "Automática (MySQL → CSV)", "mysql": "Somente MySQL",
                                          "csv": "Somente CSV tratado"}.get)
        if st.button("🔄 Reprocessar / recarregar dados", use_container_width=True):
            carregar_dados_cache.clear()
            st.rerun()

try:
    df_total, meta = carregar_dados_cache(fonte)
except Exception as exc:
    st.error(f"Não foi possível carregar os dados.\n\n**Detalhe:** {exc}")
    st.info("Confira o `.env` (DB_HOST, DB_USER, DB_PASSWORD, DB_NAME, DB_TABLE) ou use a fonte "
            "“Somente CSV tratado” (arquivo em `dados/prata/`).")
    st.stop()

df_filtrado = renderizar_sidebar(df_total, topo)
with base:
    st.caption(f"**Fonte:** {meta['fonte']}  \n**Período:** {meta['periodo']}  \n"
               f"**Registros:** {fmt_int(meta['registros'])}  \n**Processado em:** {meta['atualizado_em']}")
    st.caption("Protótipo acadêmico com dados históricos de 2016. Sem alertas em tempo real.")

if meta.get("aviso"):
    st.warning(meta["aviso"], icon="⚠️")

st.session_state["_ctx"] = {
    "df_total": df_total, "df": df_filtrado, "meta": meta,
    "selecao": selecao_atual(), "resumo_filtros": resumo_filtros(selecao_atual()),
}
navegacao.run()
