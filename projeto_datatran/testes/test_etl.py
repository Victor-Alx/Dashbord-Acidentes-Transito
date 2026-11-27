import tempfile
from pathlib import Path

import pandas as pd

from src import config, data_loader as dl
from src.etl import prata_para_ouro
from testes.helpers import df_bruto, df_exemplo


def test_normalizar_cria_colunas_derivadas():
    df = df_exemplo()
    for c in ["data", "mes", "mes_nome", "hora", "tipo_dia", "regiao", "rodovia", "rodovia_uf",
              "municipio_uf", "acidente_fatal", "pontos_severidade"]:
        assert c in df.columns
    assert df.loc[0, "rodovia"] == "BR-381"
    assert df.loc[0, "regiao"] == "Sudeste"
    assert df.loc[0, "hora"] == 23
    assert df.loc[0, "mes_nome"] == "Janeiro"


def test_normalizar_trata_nulos_sem_excluir_linhas():
    bruto = df_bruto()
    bruto.loc[0, "fase_dia"] = None
    bruto.loc[1, "br"] = None
    df = dl.normalizar(bruto)
    assert len(df) == len(bruto)
    assert df.loc[0, "fase_dia"] == "Não informado"
    assert df.loc[1, "rodovia"] == "Não informada"


def test_normalizar_aceita_alias_e_rejeita_colunas_ausentes():
    bruto = df_bruto().rename(columns={"condicao_metereologica": "condicao_meteorologica"})
    assert "condicao_metereologica" in dl.normalizar(bruto).columns
    try:
        dl.normalizar(df_bruto().drop(columns=["mortos"]))
    except ValueError as e:
        assert "mortos" in str(e)
    else:
        raise AssertionError("deveria falhar com coluna ausente")


def test_normalizar_horario_timedelta_do_mysql():
    bruto = df_bruto()
    bruto["horario"] = pd.to_timedelta(bruto["horario"])
    df = dl.normalizar(bruto)
    assert df.loc[0, "hora"] == 23 and df.loc[0, "horario"] == "23:10:00"


def test_prata_para_ouro_gera_arquivos():
    with tempfile.TemporaryDirectory() as tmp:
        prata = Path(tmp) / "prata.csv"
        df_bruto().to_csv(prata, sep=";", index=False, encoding="utf-8-sig")
        r = prata_para_ouro(prata, Path(tmp) / "ouro")
        assert r["registros"] == 6
        for nome in ["acidentes_ouro.csv.gz", "por_uf.csv", "relatorio_qualidade.json"]:
            assert (Path(tmp) / "ouro" / nome).exists()


def test_carga_do_csv_real_se_existir():
    if not config.CAMINHO_CSV_PRATA.exists():
        return
    df, meta = dl.carregar_dados("csv")
    assert meta["registros"] == len(df) > 90000
    assert df["id"].is_unique
