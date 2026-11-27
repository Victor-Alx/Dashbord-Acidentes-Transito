from src import filtros as f, insights as ins, validacao as v
from testes.helpers import df_exemplo


def test_sem_filtros_retorna_tudo():
    df = df_exemplo()
    assert len(f.aplicar_filtros(df, {"uf": [], "hora": (0, 23), "busca": ""})) == len(df)


def test_filtros_combinados():
    df = df_exemplo()
    r = f.aplicar_filtros(df, {"uf": ["MG", "SC"], "tipo_pista": ["Simples"], "hora": (0, 23)})
    assert set(r["id"]) == {1}
    assert set(f.aplicar_filtros(df, {"hora": (0, 5)})["id"]) == {4}


def test_busca_por_municipio_e_rodovia():
    df = df_exemplo()
    assert set(f.aplicar_filtros(df, {"busca": "betim"})["id"]) == {1, 2}
    assert set(f.aplicar_filtros(df, {"busca": "BR-101"})["id"]) == {5, 6}


def test_filtro_sem_resultado_devolve_vazio_sem_erro():
    df = df_exemplo()
    r = f.aplicar_filtros(df, {"uf": ["AC"]})
    assert r.empty
    assert ins.gerar_insights(r) == [] and ins.problema_central(r) is None


def test_resumo_dos_filtros():
    assert "sem filtros" in f.resumo_filtros({"uf": [], "hora": (0, 23), "busca": ""})
    assert "UF" in f.resumo_filtros({"uf": ["MG"], "hora": (0, 23)}) or "Estado" in f.resumo_filtros({"uf": ["MG"], "hora": (0, 23)})


def test_validacao_detecta_inconsistencias():
    df = df_exemplo().copy()
    assert v.relatorio_qualidade(df)["registros_com_problema_critico"] == 0
    df.loc[0, "mortos"] = 99                        # mortos > pessoas e soma inconsistente
    rel = v.relatorio_qualidade(df)
    assert rel["registros_com_problema_critico"] >= 1
    assert rel["verificacoes"].set_index("verificação").loc["Mortos maiores que pessoas", "registros"] == 1
