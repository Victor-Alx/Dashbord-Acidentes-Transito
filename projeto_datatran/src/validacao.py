"""Relatório de qualidade dos dados (usado na página 07 e no teste de integridade)."""
from __future__ import annotations

import pandas as pd

from .data_loader import COLUNAS_OBRIGATORIAS
from .utils import NOME_UF


def relatorio_qualidade(df: pd.DataFrame) -> dict:
    n = len(df)
    base = [c for c in COLUNAS_OBRIGATORIAS if c in df.columns]
    nulos = df[base].isna().sum()
    nulos_tab = pd.DataFrame({"coluna": nulos.index, "nulos": nulos.values})
    nulos_tab["% do total"] = (nulos_tab["nulos"] / max(n, 1) * 100).round(3)

    # (nome, máscara, crítico?, tratamento)
    regras = [
        ("ID repetido", df["id"].duplicated(keep=False), True, "Mantido e sinalizado (alerta_id_duplicado) — rastreável."),
        ("UF inválida", ~df["uf"].isin(NOME_UF), True, "Verificar origem."),
        ("Data nula ou fora de 2016", df["data"].isna() | (df["data"].dt.year != 2016), True, "Verificar origem."),
        ("Horário inválido", df["hora"].isna() | (df["hora"] > 23), True, "Verificar origem."),
        ("Mortos maiores que pessoas", df["mortos"] > df["pessoas"], True, "Verificar origem."),
        ("Soma de pessoas diferente de mortos+feridos+ilesos+ignorados",
         df["pessoas"] != (df["mortos"] + df["feridos"] + df["ilesos"] + df["ignorados"]), True,
         "Mantido e sinalizado (alerta_soma_pessoas)."),
        ("Feridos diferente de leves+graves", df["feridos"] != (df["feridos_leves"] + df["feridos_graves"]), True,
         "Verificar origem."),
        ("Pessoas ou veículos menores que 1", (df["pessoas"] < 1) | (df["veiculos"] < 1), False, "Revisar."),
        ("Quilômetro nulo ou igual a 0", df["km"].isna() | (df["km"] == 0), False,
         "Mantido; trechos por km ignoram km nulo. km=0 pode ser início de rodovia ou erro."),
        ("Rodovia (BR) não informada", df["rodovia"] == "Não informada", False, "Mantido como 'Não informada'."),
        ("Causa genérica 'Outras'", df["causa_acidente"] == "Outras", False, "Limitação analítica — destacada nos gráficos."),
        ("Classificação 'Ignorado'", df["classificacao_acidente"].isin(["Ignorado", "Não informado"]), False, "Mantido."),
        ("Meteorologia 'Ignorada'", df["condicao_metereologica"].isin(["Ignorada", "Não informado"]), False, "Mantido."),
    ]
    linhas, critico_alguma = [], pd.Series(False, index=df.index)
    for nome, m, critico, tratamento in regras:
        m = m.fillna(False)
        if critico:
            critico_alguma |= m
        linhas.append({"verificação": nome, "registros": int(m.sum()),
                       "% do total": round(m.sum() / max(n, 1) * 100, 3),
                       "tipo": "Crítica" if critico else "Observação", "tratamento": tratamento})
    alertas = {c: int(df[c].sum()) for c in df.columns if c.startswith("alerta_")}
    pct_critico = critico_alguma.mean() * 100 if n else 0.0
    situacao = ("Boa" if pct_critico < 1 else "Atenção" if pct_critico < 5 else "Crítica")
    return {
        "registros": n, "colunas": df.shape[1], "periodo": (df["data"].min(), df["data"].max()),
        "nulos": nulos_tab, "verificacoes": pd.DataFrame(linhas), "alertas_origem": alertas,
        "registros_com_problema_critico": int(critico_alguma.sum()), "pct_critico": float(pct_critico),
        "situacao": situacao, "id_duplicados": int(df["id"].duplicated().sum()),
    }


DICIONARIO_DADOS = [
    ("id", "inteiro", "Identificador do acidente na PRF."),
    ("data_inversa", "data", "Data da ocorrência (AAAA-MM-DD)."),
    ("dia_semana", "texto", "Dia da semana (validado contra a data)."),
    ("horario", "hora", "Horário da ocorrência (HH:MM:SS)."),
    ("uf", "texto(2)", "Unidade da Federação."),
    ("br", "inteiro", "Número da rodovia federal (BR)."),
    ("km", "decimal", "Quilômetro da rodovia onde ocorreu."),
    ("municipio", "texto", "Município da ocorrência."),
    ("causa_acidente", "texto", "Causa principal registrada (inclui 'Outras', genérica)."),
    ("tipo_acidente", "texto", "Tipo do acidente (colisão frontal, saída de pista...)."),
    ("classificacao_acidente", "texto", "Sem vítimas / com feridos / com mortos / ignorado."),
    ("fase_dia", "texto", "Amanhecer, pleno dia, anoitecer, plena noite."),
    ("sentido_via", "texto", "Crescente ou decrescente."),
    ("condicao_metereologica", "texto", "Condição do tempo (grafia original da PRF)."),
    ("tipo_pista", "texto", "Simples, dupla ou múltipla."),
    ("tracado_via", "texto", "Reta, curva ou cruzamento."),
    ("uso_solo", "texto", "Rural ou urbano."),
    ("pessoas", "inteiro", "Pessoas envolvidas (mortos+feridos+ilesos+ignorados)."),
    ("mortos", "inteiro", "Pessoas mortas."),
    ("feridos_leves", "inteiro", "Feridos leves."),
    ("feridos_graves", "inteiro", "Feridos graves."),
    ("ilesos", "inteiro", "Pessoas ilesas."),
    ("ignorados", "inteiro", "Pessoas com estado ignorado."),
    ("feridos", "inteiro", "Feridos leves + graves."),
    ("veiculos", "inteiro", "Veículos envolvidos."),
    ("linha_origem", "inteiro", "Linha no arquivo bruto (rastreabilidade bronze → prata)."),
    ("alerta_*", "0/1", "Sinalizadores de qualidade criados no tratamento (duplicidade, BR inválida, soma de pessoas, extremos...)."),
    ("— derivadas (criadas ao carregar) —", "", ""),
    ("data, mes, mes_nome, hora, tipo_dia, regiao", "vários", "Colunas de tempo e região derivadas."),
    ("rodovia, rodovia_uf, municipio_uf", "texto", "Identificadores legíveis (ex.: 'BR-101 · SC')."),
    ("acidente_fatal, pontos_severidade", "inteiro", "1 se mortos>0; 13×mortos + 4×graves + 1×leves."),
]
