"""ETL Prata -> Ouro (arquitetura Medalhão).

Bronze : dados/bronze/datatran2016.csv        (original da PRF, preservado — fornecido pelo grupo)
Prata  : dados/prata/datatran2016_tratada.csv (limpeza/padronização, já feita no ETL anterior do grupo;
                                               mantém linha_origem e colunas alerta_* para rastreabilidade)
Ouro   : dados/ouro/                          (conjunto enriquecido + agregações + relatório de qualidade)

Execução:  python -m src.etl
Os dashboards recalculam os indicadores sobre os dados filtrados; as tabelas de ouro servem
para relatórios/exportação e para conferência dos números.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pandas as pd

from . import config, indicadores as ind
from .data_loader import ler_csv, normalizar
from .validacao import relatorio_qualidade


def prata_para_ouro(caminho_prata: Path | str = config.CAMINHO_CSV_PRATA,
                    pasta_ouro: Path | str = config.PASTA_OURO) -> dict:
    pasta = Path(pasta_ouro)
    pasta.mkdir(parents=True, exist_ok=True)
    df = normalizar(ler_csv(caminho_prata))

    df.to_csv(pasta / "acidentes_ouro.csv.gz", index=False, sep=";", encoding="utf-8-sig", compression="gzip")
    agregacoes = {
        "por_uf": ind.agrupar(df, ["uf", "regiao"]),
        "por_mes": ind.serie_mensal(df),
        "por_causa": ind.agrupar(df, "causa_acidente"),
        "por_tipo": ind.agrupar(df, "tipo_acidente"),
        "por_rodovia_uf": ind.com_prioridade(ind.agrupar(df, "rodovia_uf", ordenar_por="pontos")),
        "por_municipio": ind.com_prioridade(ind.agrupar(df, "municipio_uf", ordenar_por="pontos")),
        "trechos_criticos": ind.trechos_criticos(df, 10, 20),
    }
    for nome, tab in agregacoes.items():
        tab.to_csv(pasta / f"{nome}.csv", index=False, sep=";", decimal=",", encoding="utf-8-sig")

    rel = relatorio_qualidade(df)
    resumo = {
        "gerado_em": datetime.now().isoformat(timespec="seconds"),
        "registros": rel["registros"], "situacao_qualidade": rel["situacao"],
        "pct_registros_com_problema_critico": round(rel["pct_critico"], 4),
        "alertas_origem": rel["alertas_origem"], "kpis": ind.calcular_kpis(df),
    }
    (pasta / "relatorio_qualidade.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    return resumo


if __name__ == "__main__":
    r = prata_para_ouro()
    print(f"Ouro gerado: {r['registros']} registros · qualidade: {r['situacao_qualidade']}")
