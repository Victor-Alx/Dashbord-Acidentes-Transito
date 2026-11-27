"""Constantes, formatação pt-BR e componentes visuais reutilizáveis."""
from __future__ import annotations

import html
import math

from .config import RAIZ

CORES = {
    "principal": "#0B2545",   # azul-escuro: identidade
    "info": "#4FA3E0",        # azul-claro: informações gerais
    "grave": "#D62839",       # vermelho: gravidade
    "atencao": "#F2B705",     # amarelo: atenção
    "favoravel": "#2E9E6B",   # verde: situação favorável (só com critério válido)
    "neutro": "#8A94A6",      # cinza: complementar / limitações
}

DIAS_SEMANA = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho",
         "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

NOME_UF = {
    "AC": "Acre", "AL": "Alagoas", "AP": "Amapá", "AM": "Amazonas", "BA": "Bahia", "CE": "Ceará",
    "DF": "Distrito Federal", "ES": "Espírito Santo", "GO": "Goiás", "MA": "Maranhão",
    "MT": "Mato Grosso", "MS": "Mato Grosso do Sul", "MG": "Minas Gerais", "PA": "Pará",
    "PB": "Paraíba", "PR": "Paraná", "PE": "Pernambuco", "PI": "Piauí", "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte", "RS": "Rio Grande do Sul", "RO": "Rondônia", "RR": "Roraima",
    "SC": "Santa Catarina", "SP": "São Paulo", "SE": "Sergipe", "TO": "Tocantins",
}

REGIAO_POR_UF = {
    **{u: "Norte" for u in ["AC", "AM", "AP", "PA", "RO", "RR", "TO"]},
    **{u: "Nordeste" for u in ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"]},
    **{u: "Centro-Oeste" for u in ["DF", "GO", "MS", "MT"]},
    **{u: "Sudeste" for u in ["ES", "MG", "RJ", "SP"]},
    **{u: "Sul" for u in ["PR", "RS", "SC"]},
}

CATEGORIAS_GENERICAS = ("Outras", "Não informado", "Ignorada", "Ignorado")


# ----------------------------------------------------------------- formatação
def _vazio(v) -> bool:
    return v is None or (isinstance(v, float) and math.isnan(v))


def fmt_int(v) -> str:
    if _vazio(v):
        return "—"
    return f"{int(round(v)):,}".replace(",", ".")


def fmt_dec(v, casas: int = 1) -> str:
    if _vazio(v):
        return "—"
    s = f"{v:,.{casas}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


def fmt_pct(v, casas: int = 1) -> str:
    return "—" if _vazio(v) else fmt_dec(v, casas) + "%"


# ----------------------------------------------------------------- componentes
def injetar_css() -> None:
    import streamlit as st

    caminho = RAIZ / "assets" / "css" / "estilo.css"
    if caminho.exists():
        st.markdown(f"<style>{caminho.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def cabecalho(titulo: str, mensagem: str, ctx: dict | None = None, icone: str = "") -> None:
    """Topo padrão: título, mensagem central da página e contexto dos filtros."""
    import streamlit as st

    contexto = ""
    if ctx is not None:
        total, atual = len(ctx["df_total"]), len(ctx["df"])
        contexto = (f"{fmt_int(atual)} de {fmt_int(total)} acidentes na seleção · "
                    f"{ctx['resumo_filtros']}")
    st.markdown(
        f"""<div class="hero"><div class="hero-ctx">{html.escape(contexto)}</div>
        <h1>{html.escape((icone + ' ') if icone else '')}{html.escape(titulo)}</h1>
        <p>{html.escape(mensagem)}</p></div>""",
        unsafe_allow_html=True,
    )


def render_kpis(itens: list[tuple], por_linha: int | None = None) -> None:
    """itens: (rótulo, valor já formatado, ajuda, tom) — tom: principal|grave|atencao|info|neutro."""
    import streamlit as st

    colunas = st.columns(por_linha or len(itens))
    for col, (rotulo, valor, ajuda, tom) in zip(colunas, itens):
        col.markdown(
            f"""<div class="kpi kpi-{tom}" title="{html.escape(ajuda)}">
            <div class="kpi-rot">{html.escape(rotulo)}</div>
            <div class="kpi-val">{html.escape(str(valor))}</div></div>""",
            unsafe_allow_html=True,
        )


def cartao_insight(titulo: str, evidencia: str, acao: str, eixo: str, tom: str = "info") -> None:
    import streamlit as st

    st.markdown(
        f"""<div class="insight insight-{tom}"><div class="insight-eixo">{html.escape(eixo)}</div>
        <div class="insight-tit">{html.escape(titulo)}</div>
        <div class="insight-ev">{html.escape(evidencia)}</div>
        <div class="insight-acao"><b>Ação sugerida:</b> {html.escape(acao)}</div></div>""",
        unsafe_allow_html=True,
    )


def aviso_sem_dados() -> None:
    import streamlit as st

    st.info("Nenhum acidente corresponde aos filtros selecionados. "
            "Use **Limpar filtros** na barra lateral ou amplie a seleção.", icon="ℹ️")


def nota_metodologica(texto: str) -> None:
    import streamlit as st

    st.caption(f"ℹ️ {texto}")


def csv_bytes(df) -> bytes:
    """CSV em UTF-8 com BOM e separador ';' (abre direto no Excel em português)."""
    return df.to_csv(index=False, sep=";", decimal=",").encode("utf-8-sig")
