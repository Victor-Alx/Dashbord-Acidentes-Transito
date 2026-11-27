"""Dados sintéticos pequenos e determinísticos para os testes (sem depender do CSV real)."""
import pandas as pd

from src.data_loader import normalizar

LINHAS = [
    # id, data, dia, hora, uf, br, km, municipio, causa, tipo, classif, fase, sentido, meteo, pista, tracado, solo, pes, mor, fl, fg, il, ig, fer, vei
    (1, "2016-01-02", "Sábado", "23:10:00", "MG", 381, 450.0, "BETIM", "Velocidade incompatível", "Colisão frontal", "Com Vítimas Fatais", "Plena noite", "Crescente", "Chuva", "Simples", "Curva", "Rural", 4, 2, 1, 1, 0, 0, 2, 2),
    (2, "2016-01-03", "Domingo", "10:00:00", "MG", 381, 455.0, "BETIM", "Falta de atenção", "Colisão traseira", "Com Vítimas Feridas", "Pleno dia", "Crescente", "Ceu Claro", "Dupla", "Reta", "Urbano", 2, 0, 1, 0, 1, 0, 1, 2),
    (3, "2016-02-10", "Quarta", "07:30:00", "SP", 116, 100.0, "GUARULHOS", "Outras", "Saída de Pista", "Sem Vítimas", "Pleno dia", "Decrescente", "Nublado", "Dupla", "Reta", "Urbano", 1, 0, 0, 0, 1, 0, 0, 1),
    (4, "2016-02-11", "Quinta", "02:00:00", "BA", 116, 300.5, "FEIRA DE SANTANA", "Dormindo", "Colisão frontal", "Com Vítimas Fatais", "Plena noite", "Decrescente", "Ceu Claro", "Simples", "Reta", "Rural", 3, 1, 0, 1, 1, 0, 1, 2),
    (5, "2016-03-05", "Sábado", "18:15:00", "SC", 101, 205.0, "PALHOCA", "Falta de atenção", "Colisão lateral", "Com Vítimas Feridas", "Anoitecer", "Crescente", "Ceu Claro", "Múltipla", "Reta", "Urbano", 3, 0, 2, 0, 1, 0, 2, 2),
    (6, "2016-03-07", "Segunda", "12:00:00", "SC", 101, 206.0, "PALHOCA", "Outras", "Colisão traseira", "Sem Vítimas", "Pleno dia", "Crescente", "Sol", "Múltipla", "Reta", "Urbano", 2, 0, 0, 0, 2, 0, 0, 2),
]
COLUNAS = ["id", "data_inversa", "dia_semana", "horario", "uf", "br", "km", "municipio", "causa_acidente",
           "tipo_acidente", "classificacao_acidente", "fase_dia", "sentido_via", "condicao_metereologica",
           "tipo_pista", "tracado_via", "uso_solo", "pessoas", "mortos", "feridos_leves", "feridos_graves",
           "ilesos", "ignorados", "feridos", "veiculos"]


def df_bruto() -> pd.DataFrame:
    return pd.DataFrame(LINHAS, columns=COLUNAS)


def df_exemplo() -> pd.DataFrame:
    return normalizar(df_bruto())
