"""Filtros globais (st.session_state) e função pura de aplicação, testável sem Streamlit."""
from __future__ import annotations

import pandas as pd

from .utils import DIAS_SEMANA, MESES

FILTROS_MULTI = [
    ("f_regiao", "regiao", "Região"),
    ("f_uf", "uf", "Estado (UF)"),
    ("f_municipio", "municipio_uf", "Município"),
    ("f_rodovia", "rodovia", "Rodovia (BR)"),
    ("f_mes", "mes_nome", "Mês"),
    ("f_dia", "dia_semana", "Dia da semana"),
    ("f_causa", "causa_acidente", "Causa do acidente"),
    ("f_tipo", "tipo_acidente", "Tipo de acidente"),
    ("f_class", "classificacao_acidente", "Classificação"),
    ("f_meteo", "condicao_metereologica", "Condição meteorológica"),
    ("f_pista", "tipo_pista", "Tipo de pista"),
    ("f_fase", "fase_dia", "Fase do dia"),
    ("f_solo", "uso_solo", "Uso do solo"),
]
_ROTULO = {col: rot for _, col, rot in FILTROS_MULTI}
_ORDEM = {"mes_nome": MESES, "dia_semana": DIAS_SEMANA}


# ------------------------------------------------------------------ lógica pura
def aplicar_filtros(df: pd.DataFrame, selecao: dict) -> pd.DataFrame:
    """selecao: {coluna: [valores]} + 'hora': (ini, fim) + 'busca': texto. Vazio = sem filtro."""
    mascara = pd.Series(True, index=df.index)
    for coluna, valores in selecao.items():
        if coluna == "hora":
            ini, fim = valores
            if (ini, fim) != (0, 23):
                mascara &= df["hora"].between(ini, fim)
        elif coluna == "busca":
            texto = (valores or "").strip()
            if texto:
                mascara &= (df["municipio_uf"].str.contains(texto, case=False, na=False, regex=False)
                            | df["rodovia_uf"].str.contains(texto, case=False, na=False, regex=False))
        elif valores:
            mascara &= df[coluna].isin(valores)
    return df[mascara]


def resumo_filtros(selecao: dict) -> str:
    partes = []
    for coluna, valores in selecao.items():
        if coluna == "hora" and tuple(valores) != (0, 23):
            partes.append(f"Horário: {valores[0]}h–{valores[1]}h")
        elif coluna == "busca" and (valores or "").strip():
            partes.append(f"Busca: “{valores.strip()}”")
        elif coluna not in ("hora", "busca") and valores:
            lista = ", ".join(map(str, valores[:3])) + ("…" if len(valores) > 3 else "")
            partes.append(f"{_ROTULO.get(coluna, coluna)}: {lista}")
    return " · ".join(partes) if partes else "sem filtros (Brasil, 2016)"


def _opcoes(serie: pd.Series, coluna: str) -> list:
    valores = [v for v in serie.dropna().unique()]
    if coluna in _ORDEM:
        return [v for v in _ORDEM[coluna] if v in valores]
    return sorted(valores)


# ------------------------------------------------------------------ Streamlit
def inicializar_estado() -> None:
    import streamlit as st

    for chave, _, _ in FILTROS_MULTI:
        st.session_state.setdefault(chave, [])
    st.session_state.setdefault("f_hora", (0, 23))
    st.session_state.setdefault("f_busca", "")


def limpar_filtros() -> None:
    import streamlit as st

    for chave, _, _ in FILTROS_MULTI:
        st.session_state[chave] = []
    st.session_state["f_hora"] = (0, 23)
    st.session_state["f_busca"] = ""


def selecao_atual() -> dict:
    import streamlit as st

    sel = {col: list(st.session_state.get(chave, [])) for chave, col, _ in FILTROS_MULTI}
    sel["hora"] = tuple(st.session_state.get("f_hora", (0, 23)))
    sel["busca"] = st.session_state.get("f_busca", "")
    return sel


def _multi(df_base: pd.DataFrame, chave: str, coluna: str, rotulo: str) -> None:
    import streamlit as st

    opcoes = _opcoes(df_base[coluna], coluna)
    # remove valores que deixaram de existir (ex.: município fora da UF escolhida)
    st.session_state[chave] = [v for v in st.session_state.get(chave, []) if v in opcoes]
    st.multiselect(rotulo, opcoes, key=chave, placeholder="Todos")


def renderizar_sidebar(df: pd.DataFrame, container) -> pd.DataFrame:
    """Desenha os filtros no container e devolve o DataFrame filtrado."""
    import streamlit as st

    inicializar_estado()
    with container:
        st.markdown("### 🎛️ Filtros")
        st.button("🧹 Limpar filtros", on_click=limpar_filtros, use_container_width=True)
        st.text_input("🔎 Buscar município ou rodovia", key="f_busca", placeholder="ex.: Betim ou BR-381")

        _multi(df, "f_regiao", "regiao", "Região")
        base_uf = df if not st.session_state["f_regiao"] else df[df["regiao"].isin(st.session_state["f_regiao"])]
        _multi(base_uf, "f_uf", "uf", "Estado (UF)")

        base_loc = base_uf if not st.session_state["f_uf"] else base_uf[base_uf["uf"].isin(st.session_state["f_uf"])]
        with st.expander("📍 Município e rodovia"):
            _multi(base_loc, "f_municipio", "municipio_uf", "Município")
            _multi(base_loc, "f_rodovia", "rodovia", "Rodovia (BR)")
        with st.expander("🕒 Período"):
            _multi(df, "f_mes", "mes_nome", "Mês")
            _multi(df, "f_dia", "dia_semana", "Dia da semana")
            st.slider("Horário (h)", 0, 23, key="f_hora")
            _multi(df, "f_fase", "fase_dia", "Fase do dia")
        with st.expander("🚗 Características do acidente"):
            _multi(df, "f_causa", "causa_acidente", "Causa do acidente")
            _multi(df, "f_tipo", "tipo_acidente", "Tipo de acidente")
            _multi(df, "f_class", "classificacao_acidente", "Classificação")
            _multi(df, "f_meteo", "condicao_metereologica", "Condição meteorológica")
            _multi(df, "f_pista", "tipo_pista", "Tipo de pista")
            _multi(df, "f_solo", "uso_solo", "Uso do solo")
    return aplicar_filtros(df, selecao_atual())


def contexto() -> dict:
    """Contexto compartilhado entre páginas (montado em app.py a cada execução)."""
    import streamlit as st

    if "_ctx" not in st.session_state:
        st.warning("Abra o sistema pelo arquivo principal: `streamlit run app.py`.")
        st.stop()
    return st.session_state["_ctx"]
