# Qualidade dos dados

O relatório completo é gerado em tempo de execução (`src/validacao.py`, página **Qualidade e engenharia**) e por `python -m src.etl` (`dados/ouro/relatorio_qualidade.json`).

Regras: nenhum registro é excluído arbitrariamente; suspeitos são **mantidos e sinalizados**. Verificações críticas: ID repetido, UF inválida, data/horário inválidos, mortos > pessoas, soma de pessoas e soma de feridos inconsistentes. Observações: km nulo/0, rodovia não informada, “Outras”, “Ignorado/Ignorada”.

Resultado na execução de referência: 3 registros críticos (0,003%) — situação **Boa**. Em campos categóricos, nulos viram “Não informado” ao carregar. A diferença entre `linha_origem` máxima (96.364 → 96.363 registros estimados no bruto) e os 96.362 tratados é de 1 registro (provável duplicidade removida no ETL anterior — confirme no seu `etl.py`).
