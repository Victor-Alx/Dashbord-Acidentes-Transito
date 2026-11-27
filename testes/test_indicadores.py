from src import indicadores as ind
from testes.helpers import df_exemplo


def test_kpis_basicos():
    k = ind.calcular_kpis(df_exemplo())
    assert k["acidentes"] == 6 and k["mortos"] == 3 and k["feridos_graves"] == 2
    assert k["feridos"] == k["feridos_leves"] + k["feridos_graves"]
    assert k["acidentes_fatais"] == 2
    assert round(k["pct_fatais"], 4) == round(2 / 6 * 100, 4)
    assert round(k["mortos_100"], 4) == 50.0
    assert k["principal_causa"] in ("Falta de atenção", "Outras")
    assert k["principal_causa_especifica"] == "Falta de atenção"


def test_kpis_com_dados_vazios_nao_quebram():
    k = ind.calcular_kpis(df_exemplo().iloc[0:0])
    assert k["acidentes"] == 0 and k["pct_fatais"] == 0.0 and k["principal_causa"] is None


def test_agrupar_somas_batem_com_o_total():
    df = df_exemplo()
    for coluna in ["uf", "causa_acidente", "dia_semana", "rodovia_uf"]:
        t = ind.agrupar(df, coluna)
        assert t["acidentes"].sum() == len(df)
        assert t["mortos"].sum() == df["mortos"].sum()


def test_severidade_usa_os_pesos_documentados():
    df = df_exemplo()
    esperado = ind.PESO_MORTO * df["mortos"] + ind.PESO_GRAVE * df["feridos_graves"] + ind.PESO_LEVE * df["feridos_leves"]
    assert (df["pontos_severidade"] == esperado).all()


def test_fatal_coincide_com_classificacao():
    df = df_exemplo()
    assert ((df["acidente_fatal"] == 1) == (df["classificacao_acidente"] == "Com Vítimas Fatais")).all()


def test_classificar_atencao_percentis():
    import pandas as pd
    s = pd.Series(range(1, 21))
    n = ind.classificar_atencao(s)
    # P90 de 1..20 = 18,1 -> {19,20}; P75 = 15,25 -> {16,17,18}
    assert (n == ind.NIVEL_ALTA).sum() == 2 and (n == ind.NIVEL_ATENCAO).sum() == 3
    assert (ind.classificar_atencao(pd.Series([1, 2])) == ind.NIVEL_MONITORAR).all()


def test_serie_mensal_tem_12_meses_e_matriz_tem_7x24():
    df = df_exemplo()
    assert len(ind.serie_mensal(df)) == 12 and ind.serie_mensal(df)["acidentes"].sum() == len(df)
    m = ind.matriz_hora_dia(df)
    assert m.shape == (7, 24) and m.values.sum() == len(df)


def test_media_diaria_considera_numero_de_dias():
    t = ind.media_diaria_por_tipo_dia(df_exemplo()).set_index("tipo_dia")
    assert t.loc["Dia útil", "dias"] > t.loc["Final de semana", "dias"]
    assert round(t["acidentes"].sum()) == 6


def test_trechos_criticos_respeita_minimo():
    df = df_exemplo()
    assert ind.trechos_criticos(df, 10, 2).shape[0] >= 1  # BETIM e PALHOCA têm 2 acidentes próximos
    assert ind.trechos_criticos(df, 10, 50).empty


def test_dicionario_de_indicadores_completo():
    campos = {"Nome", "Definição", "Fórmula", "Fonte", "Unidade", "Finalidade", "Limitações"}
    assert all(campos <= set(i) for i in ind.DICIONARIO_INDICADORES)
