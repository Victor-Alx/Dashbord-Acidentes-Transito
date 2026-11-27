"""Insights gerados dinamicamente a partir do DataFrame (já filtrado). Nada é texto fixo com números."""
from __future__ import annotations

import pandas as pd

from . import indicadores as ind
from .utils import fmt_dec, fmt_int, fmt_pct

AVISO_ASSOCIACAO = ("Associação estatística não é causalidade: os números indicam onde investigar, "
                    "não provam a causa.")

ACAO_POR_CAUSA = {
    "Falta de atenção": ("Campanhas educativas", "Campanhas sobre uso do celular e atenção ao dirigir; pontos de descanso em trechos longos."),
    "Velocidade incompatível": ("Fiscalização rodoviária", "Fiscalização de velocidade (eletrônica e presencial) e revisão dos limites nos trechos críticos."),
    "Ingestão de álcool": ("Fiscalização rodoviária", "Operações de lei seca em horários noturnos e finais de semana."),
    "Dormindo": ("Campanhas educativas", "Campanhas sobre fadiga ao volante e ampliação de pontos de parada e descanso."),
    "Ultrapassagem indevida": ("Avaliação da sinalização", "Auditar sinalização de proibição de ultrapassagem e avaliar faixas adicionais ou barreiras separadoras."),
    "Desobediência à sinalização": ("Avaliação da sinalização", "Verificar visibilidade e adequação da sinalização; fiscalização em cruzamentos."),
    "Não guardar distância de segurança": ("Campanhas educativas", "Campanhas sobre distância de segurança, principalmente em trechos urbanos congestionados."),
    "Animais na Pista": ("Melhorias na infraestrutura", "Cercamento, sinalização de fauna e passagens de animais nos trechos recorrentes."),
    "Defeito na via": ("Melhorias na infraestrutura", "Vistoria e manutenção de pavimento, acostamento e drenagem."),
    "Defeito mecânico em veículo": ("Campanhas educativas", "Orientação sobre revisão preventiva (pneus e freios) antes de viagens."),
    "Outras": ("Qualidade do registro", "Detalhar a causa nos boletins: 'Outras' limita qualquer ação direcionada."),
}
ACAO_POR_TIPO = {
    "Colisão frontal": ("Prevenção de acidentes graves", "Barreiras separadoras, faixas de ultrapassagem segura e fiscalização de ultrapassagens em pista simples."),
    "Atropelamento de pessoa": ("Prevenção de acidentes graves", "Passarelas, travessias semaforizadas, iluminação e redução de velocidade em trechos urbanos de rodovia."),
    "Colisão com bicicleta": ("Prevenção de acidentes graves", "Acostamentos pavimentados, ciclofaixas e sinalização de ciclistas."),
}


def _tab(df, coluna, minimo):
    t = ind.agrupar(df, coluna)
    return t[t["acidentes"] >= minimo]


def _comparar(df, coluna, a, b, minimo=30):
    """mortos por 100 acidentes de duas categorias de uma coluna; None se amostra pequena."""
    da, db = df[df[coluna].isin(a if isinstance(a, list) else [a])], df[df[coluna].isin(b if isinstance(b, list) else [b])]
    if len(da) < minimo or len(db) < minimo:
        return None
    return (da["mortos"].sum() / len(da) * 100, db["mortos"].sum() / len(db) * 100, len(da), len(db))


def gerar_insights(df: pd.DataFrame) -> list[dict]:
    """Lista de dicts: eixo, titulo, evidencia, indicador, acao, tom."""
    if df.empty:
        return []
    out, k = [], ind.calcular_kpis(df)
    media = k["mortos_100"]
    minimo = max(30, int(len(df) * 0.005))        # tipos de acidente
    minimo_loc = max(30, int(len(df) * 0.001))    # UFs e rodovias

    # 1) tipo de acidente mais letal
    t = _tab(df, "tipo_acidente", minimo).sort_values("mortos_100", ascending=False)
    if len(t):
        r = t.iloc[0]
        eixo, acao = ACAO_POR_TIPO.get(r["tipo_acidente"], ("Prevenção de acidentes graves", "Investigar as circunstâncias deste tipo de acidente nos trechos de maior ocorrência."))
        out.append({"eixo": eixo, "titulo": f"{r['tipo_acidente']} é o tipo mais letal da seleção",
                    "evidencia": f"{fmt_dec(r['mortos_100'])} mortos por 100 acidentes (média da seleção: {fmt_dec(media)}); representa {fmt_pct(r['acidentes']/len(df)*100)} dos acidentes e {fmt_pct(r['mortos']/max(k['mortos'],1)*100)} dos mortos.",
                    "indicador": "Mortos por 100 acidentes", "acao": acao, "tom": "grave"})

    # 2) causa específica com mais acidentes
    c = ind.agrupar(df, "causa_acidente")
    esp = c[~c["causa_acidente"].isin(["Outras", "Não informado"])]
    if len(esp):
        r = esp.iloc[0]
        eixo, acao = ACAO_POR_CAUSA.get(r["causa_acidente"], ("Campanhas educativas", "Direcionar ações educativas à causa predominante."))
        out.append({"eixo": eixo, "titulo": f"{r['causa_acidente']} é a principal causa específica registrada",
                    "evidencia": f"{fmt_int(r['acidentes'])} acidentes ({fmt_pct(r['acidentes']/len(df)*100)}) e {fmt_int(r['mortos'])} mortos.",
                    "indicador": "Total de acidentes por causa", "acao": acao, "tom": "atencao"})
    outras = c[c["causa_acidente"] == "Outras"]
    if len(outras) and outras.iloc[0]["acidentes"] / len(df) > 0.10:
        out.append({"eixo": "Qualidade do registro", "titulo": "Causa 'Outras' limita a análise",
                    "evidencia": f"{fmt_pct(outras.iloc[0]['acidentes']/len(df)*100)} dos acidentes e {fmt_pct(outras.iloc[0]['mortos']/max(k['mortos'],1)*100)} dos mortos estão em causa genérica.",
                    "indicador": "% de registros em 'Outras'", "acao": ACAO_POR_CAUSA["Outras"][1], "tom": "neutro"})

    # 3) noite x dia
    cmp_ = _comparar(df, "fase_dia", ["Plena noite"], ["Pleno dia"])
    if cmp_ and cmp_[0] > cmp_[1]:
        out.append({"eixo": "Fiscalização rodoviária", "titulo": "Acidentes à noite são mais letais que durante o dia",
                    "evidencia": f"Plena noite: {fmt_dec(cmp_[0])} mortos/100 acidentes; pleno dia: {fmt_dec(cmp_[1])} ({fmt_dec(cmp_[0]/cmp_[1], 1)}× maior).",
                    "indicador": "Mortos por 100 acidentes por fase do dia",
                    "acao": "Reforçar fiscalização (álcool, velocidade) e avaliar iluminação/sinalização refletiva à noite.", "tom": "grave"})

    # 4) pista simples x demais
    cmp_ = _comparar(df, "tipo_pista", ["Simples"], ["Dupla", "Múltipla"])
    if cmp_ and cmp_[0] > cmp_[1]:
        out.append({"eixo": "Melhorias na infraestrutura", "titulo": "Pista simples concentra maior letalidade",
                    "evidencia": f"Pista simples: {fmt_dec(cmp_[0])} mortos/100 acidentes; pista dupla/múltipla: {fmt_dec(cmp_[1])}.",
                    "indicador": "Mortos por 100 acidentes por tipo de pista",
                    "acao": "Priorizar duplicação, terceiras faixas e barreiras centrais nos trechos de pista simples mais críticos.", "tom": "grave"})

    # 5) rural x urbano
    cmp_ = _comparar(df, "uso_solo", ["Rural"], ["Urbano"])
    if cmp_ and abs(cmp_[0] - cmp_[1]) / max(min(cmp_[0], cmp_[1]), 0.01) > 0.2:
        maior, menor = ("Rural", "Urbano") if cmp_[0] > cmp_[1] else ("Urbano", "Rural")
        a, b = (cmp_[0], cmp_[1]) if maior == "Rural" else (cmp_[1], cmp_[0])
        out.append({"eixo": "Prevenção de acidentes graves", "titulo": f"Acidentes em área {maior.lower()} são mais letais",
                    "evidencia": f"{maior}: {fmt_dec(a)} mortos/100 acidentes; {menor.lower()}: {fmt_dec(b)}.",
                    "indicador": "Mortos por 100 acidentes por uso do solo",
                    "acao": "Adequar o conjunto de medidas ao ambiente: velocidade e travessias no urbano; sinalização e infraestrutura no rural.", "tom": "atencao"})

    # 6) fim de semana
    m = ind.media_diaria_por_tipo_dia(df)
    if len(m) == 2 and (m["dias"] > 0).all():
        fs = m[m["tipo_dia"] == "Final de semana"].iloc[0]; du = m[m["tipo_dia"] == "Dia útil"].iloc[0]
        if fs["media_diaria"] > du["media_diaria"] * 1.05:
            out.append({"eixo": "Fiscalização rodoviária", "titulo": "Finais de semana têm média diária maior de acidentes",
                        "evidencia": f"{fmt_dec(fs['media_diaria'])} acidentes/dia no fim de semana contra {fmt_dec(du['media_diaria'])} em dias úteis.",
                        "indicador": "Média diária por tipo de dia",
                        "acao": "Concentrar operações educativas e de fiscalização de sexta à noite ao domingo.", "tom": "atencao"})

    # 7) UF e rodovia mais severas
    u = _tab(df, "uf", minimo_loc).sort_values("mortos_100", ascending=False)
    if len(u) > 1:
        r = u.iloc[0]
        out.append({"eixo": "Investigação de trechos críticos", "titulo": f"{r['uf']} tem a maior letalidade por acidente entre as UFs",
                    "evidencia": f"{fmt_dec(r['mortos_100'])} mortos/100 acidentes ({fmt_int(r['acidentes'])} acidentes). UF com mais acidentes: {k['uf_top']} ({fmt_int(k['uf_top_acidentes'])}) — volume e gravidade apontam prioridades diferentes.",
                    "indicador": "Mortos por 100 acidentes por UF", "acao": "Investigar rodovias e trechos da UF com maior pontuação de severidade.", "tom": "grave"})
    rod = _tab(df, "rodovia_uf", max(minimo_loc, 50)).sort_values("mortos_100", ascending=False)
    if len(rod):
        r = rod.iloc[0]
        out.append({"eixo": "Investigação de trechos críticos", "titulo": f"{r['rodovia_uf']} é o trecho de rodovia mais letal (mín. {max(minimo_loc, 50)} acidentes)",
                    "evidencia": f"{fmt_dec(r['mortos_100'])} mortos/100 acidentes, {fmt_int(r['mortos'])} mortos em {fmt_int(r['acidentes'])} acidentes.",
                    "indicador": "Mortos por 100 acidentes por rodovia/UF", "acao": "Levantar trechos (km) críticos e avaliar sinalização, geometria e fiscalização.", "tom": "grave"})
    return out


def problema_central(df: pd.DataFrame) -> dict | None:
    """Mede, nos dados, quanta gravidade se concentra em colisões frontais/atropelamentos e em
    pista simples rural noturna — hipóteses avaliadas após a exploração, calculadas dinamicamente."""
    if df.empty or df["mortos"].sum() == 0:
        return None
    graves = df["tipo_acidente"].isin(["Colisão frontal", "Atropelamento de pessoa"])
    ps = (df["tipo_pista"] == "Simples") & (df["uso_solo"] == "Rural")
    noite = df["fase_dia"].isin(["Plena noite", "Anoitecer", "Amanhecer"])
    return {
        "frontal_atropelamento": ind.participacao(df, graves),
        "pista_simples_rural": ind.participacao(df, ps),
        "pista_simples_rural_noite": ind.participacao(df, ps & noite),
        "mortos_100_geral": float(df["mortos"].sum() / len(df) * 100),
        "mortos_100_frontal_atrop": float(df.loc[graves, "mortos"].sum() / max(graves.sum(), 1) * 100),
        "mortos_100_ps_rural_noite": float(df.loc[ps & noite, "mortos"].sum() / max((ps & noite).sum(), 1) * 100),
    }


def recomendacoes_por_causa(df: pd.DataFrame, limite: int = 4) -> list[tuple[str, str, str]]:
    """(causa, eixo, ação) para as principais causas do recorte — usado no ViaSegura."""
    if df.empty:
        return []
    c = ind.agrupar(df, "causa_acidente")
    return [(r["causa_acidente"], *ACAO_POR_CAUSA.get(r["causa_acidente"], ("Campanhas educativas", "Ação educativa direcionada.")))
            for _, r in c.head(limite).iterrows()]
