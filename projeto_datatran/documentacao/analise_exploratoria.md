# Análise exploratória — datatran2016_tratada.csv

Executada com Python/Pandas sobre o arquivo tratado enviado pelo grupo (valores conferidos na execução).

| Item | Resultado |
|---|---|
| Registros / colunas | 96.362 / 34 (25 de dados + `linha_origem` + 8 `alerta_*`) |
| Formato | CSV UTF-8 com BOM, separador `;`, ponto decimal, datas AAAA-MM-DD |
| Período | 01/01/2016 a 31/12/2016 |
| IDs repetidos | 0 (1 registro tem `alerta_id_duplicado`: o duplicado foi tratado antes) |
| Nulos | `br` 1, `classificacao_acidente` 1, `fase_dia` 1, `condicao_metereologica` 3 |
| Soma de pessoas ≠ mortos+feridos+ilesos+ignorados | 3 registros |
| Outliers sinalizados | pessoas extremas 456 · veículos extremos 263 · km extremo 6 |
| Acidentes fatais | 5.355 (5,56%) — idêntico à classificação “Com Vítimas Fatais” |
| Mortos / feridos graves / leves | 6.398 / 21.423 / 65.247 |
| Pessoas / veículos envolvidos | 216.259 / 158.110 |

## Distribuições e achados
- **Volume:** MG (14.371), PR (11.032), SC (10.605). **Gravidade (mortos/100 acidentes):** MA 14,6; AM 13,2; TO 13,0; BA 11,1 — volume e gravidade apontam para lugares diferentes.
- **Causas:** “Falta de atenção” 27,4% e “Outras” 25,6% (genérica). Velocidade incompatível: 12.322 acidentes.
- **Tipos mais letais:** colisão frontal 39,4 mortos/100 acidentes (5,4% dos acidentes, 32,4% dos mortos); atropelamento de pessoa 28,4. Média geral: 6,6.
- **Fatores associados à gravidade:** pista simples 8,9 × dupla 4,0; rural 8,7 × urbano 4,3; plena noite 9,6 × pleno dia 4,6; domingo 9,3 (maior).
- **Horário:** o pico de acidentes é no fim da tarde (18h: 7.126), mas a maior letalidade é de madrugada (03h: 11,6 mortos/100).
- **Trechos:** BR-101/SC (5.050 acidentes), BR-116/SP, BR-381/MG lideram em volume; MA-BR316 (20,0 mortos/100) e TO-BR153 (13,1) lideram em letalidade entre os de amostra relevante.

## Hipóteses avaliadas (problema escolhido após a análise)
1. Falta de atenção: maior volume, mas letalidade abaixo da média (4,6/100). Importante para campanhas, não é o maior problema de gravidade.
2. Velocidade incompatível: volume alto e letalidade acima da média (7,4/100).
3. Concentração em rodovias: volume concentrado em BR-101, BR-116, BR-381.
4. Períodos graves: noite/madrugada e fins de semana.
5. Municípios graves: lista dinâmica na página Inteligência.

**Problema escolhido:** a gravidade se concentra em poucos cenários — **colisões frontais e atropelamentos de pessoas (≈9% dos acidentes, ≈48% dos mortos)**, e **pista simples em área rural (≈35% dos acidentes, ≈58% dos mortos)**, agravados à noite. Percentuais recalculados pelo app a cada filtro (`insights.problema_central`).

## Limitações
Sem fluxo de veículos (não há taxa de risco); um único ano; “Outras” concentra 25,6% das causas e 35,3% dos mortos; associação não é causalidade.
