import pandas as pd
import streamlit as st

from src import config, indicadores as ind
from src.filtros import contexto
from src.utils import cabecalho, fmt_int, fmt_pct, render_kpis
from src.validacao import DICIONARIO_DADOS, relatorio_qualidade

ctx = contexto()
df, meta = ctx["df_total"], ctx["meta"]  # qualidade é sempre da base completa, não do filtro
cabecalho("Qualidade e engenharia de dados",
          "Como a base foi tratada, o que foi verificado e por que os números deste painel são confiáveis.",
          None, "🛠️")


@st.cache_data(show_spinner="Verificando qualidade…")
def _rel(_df, chave: str):  # _df não entra no hash; a chave identifica a carga atual
    return relatorio_qualidade(_df)


rel = _rel(df, f"{meta['fonte']}|{meta['atualizado_em']}|{len(df)}")
origem_n = int(df["linha_origem"].max() - 1) if "linha_origem" in df.columns else None

render_kpis([
    ("Registros no bruto (estimado)", fmt_int(origem_n) if origem_n else "—",
     "Estimado pela maior linha_origem menos o cabeçalho. Confira com o arquivo bronze.", "neutro"),
    ("Registros tratados", fmt_int(rel["registros"]), "Linhas na base prata", "principal"),
    ("Colunas", fmt_int(rel["colunas"]), "Inclui derivadas", "info"),
    ("Com problema crítico", f"{fmt_int(rel['registros_com_problema_critico'])} · {fmt_pct(rel['pct_critico'], 3)}",
     "Registros em alguma verificação crítica (mantidos e sinalizados)", "atencao"),
    ("Situação da qualidade", rel["situacao"], "Boa < 1% · Atenção < 5% · Crítica ≥ 5% de registros com problema crítico",
     "favoravel" if rel["situacao"] == "Boa" else "atencao"),
])
c = st.columns(4)
c[0].caption(f"**Fonte:** {meta['fonte']}")
c[1].caption(f"**Origem do dado:** {meta['origem_dado']}")
c[2].caption(f"**Período:** {meta['periodo']}")
c[3].caption(f"**Processado em:** {meta['atualizado_em']}")

t1, t2, t3, t4, t5 = st.tabs(["✅ Verificações", "🧩 ETL e Medalhão", "📋 Dicionário de dados", "📐 Dicionário de indicadores",
                              "🔁 Bruto × tratado"])
with t1:
    st.markdown("**Verificações aplicadas** — nenhum registro foi excluído arbitrariamente; casos suspeitos são mantidos e sinalizados.")
    st.dataframe(rel["verificacoes"], use_container_width=True, hide_index=True)
    a, b = st.columns(2)
    with a:
        st.markdown("**Valores nulos (antes do preenchimento)**")
        st.dataframe(rel["nulos"][rel["nulos"]["nulos"] > 0], use_container_width=True, hide_index=True)
        st.caption("Nulos em campos categóricos viram “Não informado” ao carregar; nulos em números viram 0 (só nas contagens de pessoas).")
    with b:
        st.markdown("**Alertas criados no tratamento (rastreabilidade)**")
        st.dataframe(pd.DataFrame({"alerta": rel["alertas_origem"].keys(), "registros": rel["alertas_origem"].values()}),
                     use_container_width=True, hide_index=True)
with t2:
    st.graphviz_chart("""
    digraph ETL { rankdir=LR; node [shape=box, style="rounded,filled", fontname="Helvetica", color="#0B2545", fillcolor="#F1F5FA"];
      raw [label="PRF\\ndatatran2016.csv"]; bronze [label="BRONZE\\nbruto preservado", fillcolor="#E4D2B8"];
      prata [label="PRATA\\nlimpeza, tipos, padrão,\\nalertas, linha_origem", fillcolor="#D5DCE6"];
      mysql [label="MySQL\\ntabela acidentes", shape=cylinder, fillcolor="#CFE6F7"];
      ouro [label="OURO\\nderivadas, agregações,\\nrelatório de qualidade", fillcolor="#F7E3A1"];
      app [label="Streamlit\\n8 páginas + MVP", fillcolor="#C9EBD9"];
      raw -> bronze -> prata -> mysql -> app; prata -> ouro; ouro -> app [style=dashed, label="CSV (fallback)"]; }
    """)
    st.markdown(
        "- **Bronze:** arquivo original da PRF, sem alterações (`dados/bronze/`).\n"
        "- **Prata:** padronização de textos, tipos, datas e horários; validação de BR, dia da semana e somas de vítimas; "
        "sinalizadores `alerta_*`; `linha_origem` liga cada linha ao bruto.\n"
        "- **Ouro:** colunas derivadas (mês, região, rodovia, severidade), agregações e relatório (`python -m src.etl`).\n"
        "- **Banco:** a prata é carregada no MySQL; a aplicação lê do banco e, se ele estiver indisponível, usa o CSV da prata.")
with t3:
    st.dataframe(pd.DataFrame(DICIONARIO_DADOS, columns=["Coluna", "Tipo", "Descrição"]), use_container_width=True, hide_index=True)
with t4:
    st.dataframe(pd.DataFrame(ind.DICIONARIO_INDICADORES), use_container_width=True, hide_index=True)
with t5:
    bronze = sorted(config.PASTA_BRONZE.glob("*.csv"))
    if not bronze:
        st.info("Coloque o arquivo original (ex.: `datatran2016.csv`) em `dados/bronze/` para ver a comparação "
                "bruto × tratado. Sem ele, mostramos apenas o que a base tratada permite verificar.")
    else:
        @st.cache_data(show_spinner="Lendo o bruto…")
        def _bruto(caminho: str):
            for enc in ("utf-8-sig", "latin-1"):
                try:
                    return pd.read_csv(caminho, sep=";", encoding=enc, low_memory=False)
                except UnicodeDecodeError:
                    continue
            return pd.read_csv(caminho, sep=";", encoding="latin-1", low_memory=False, on_bad_lines="skip")

        b = _bruto(str(bronze[0]))
        comp = pd.DataFrame({
            "medida": ["Registros", "Colunas", "Células nulas", "IDs repetidos"],
            "bruto": [len(b), b.shape[1], int(b.isna().sum().sum()), int(b["id"].duplicated().sum()) if "id" in b else None],
            "tratado": [len(df), df.shape[1], int(df.isna().sum().sum()), int(df["id"].duplicated().sum())]})
        st.dataframe(comp, use_container_width=True, hide_index=True)
        st.caption(f"Arquivo bruto: {bronze[0].name}")
