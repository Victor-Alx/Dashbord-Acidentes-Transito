# Dicionário de indicadores

Gerado a partir de `src/indicadores.py` (fonte única das regras).

## Total de acidentes
- **Definição:** Ocorrências registradas pela PRF.
- **Fórmula:** contagem de linhas
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** acidentes
- **Finalidade:** Dimensionar o problema.
- **Limitações:** Não considera fluxo de veículos: não é taxa de risco.

## Total de mortos
- **Definição:** Soma de óbitos registrados nos acidentes.
- **Fórmula:** Σ mortos
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pessoas
- **Finalidade:** Medir o impacto humano.
- **Limitações:** Óbitos após o atendimento/no hospital podem não constar.

## Total de feridos
- **Definição:** Feridos leves + feridos graves.
- **Fórmula:** Σ feridos
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pessoas
- **Finalidade:** Medir vítimas não fatais.
- **Limitações:** Classificação leve/grave feita no registro.

## Total de feridos graves
- **Definição:** Feridos com lesões graves.
- **Fórmula:** Σ feridos_graves
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pessoas
- **Finalidade:** Priorizar prevenção de casos graves.
- **Limitações:** Critério de 'grave' depende do registro policial.

## Total de feridos leves
- **Definição:** Feridos com lesões leves.
- **Fórmula:** Σ feridos_leves
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pessoas
- **Finalidade:** Completar o quadro de vítimas.
- **Limitações:** Mesmas do indicador anterior.

## Pessoas envolvidas
- **Definição:** Todas as pessoas nos acidentes (mortos, feridos, ilesos, ignorados).
- **Fórmula:** Σ pessoas
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pessoas
- **Finalidade:** Diferenciar envolvidos de vítimas.
- **Limitações:** Envolvidas ≠ vítimas.

## Veículos envolvidos
- **Definição:** Soma de veículos nos acidentes.
- **Fórmula:** Σ veiculos
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** veículos
- **Finalidade:** Dimensionar a complexidade das ocorrências.
- **Limitações:** Valores extremos sinalizados (alerta_veiculos_extremos).

## Acidentes fatais
- **Definição:** Acidentes com ao menos 1 morto.
- **Fórmula:** contagem de linhas com mortos > 0
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** acidentes
- **Finalidade:** Focar nos desfechos mais graves.
- **Limitações:** Igual a 'Com Vítimas Fatais' em 2016.

## % de acidentes fatais
- **Definição:** Parcela dos acidentes que tiveram morte.
- **Fórmula:** acidentes fatais ÷ acidentes × 100
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** %
- **Finalidade:** Comparar gravidade entre recortes de tamanhos diferentes.
- **Limitações:** Amostras pequenas oscilam muito; usamos mínimo de acidentes nos rankings.

## Mortos por 100 acidentes
- **Definição:** Letalidade média por acidente.
- **Fórmula:** mortos ÷ acidentes × 100
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** mortos/100 acidentes
- **Finalidade:** Separar frequência de gravidade.
- **Limitações:** Não é mortes por habitante nem por veículo-km.

## Feridos graves por 100 acidentes
- **Definição:** Gravidade não fatal média.
- **Fórmula:** feridos graves ÷ acidentes × 100
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** graves/100 acidentes
- **Finalidade:** Complementar a letalidade.
- **Limitações:** Mesmas do indicador de feridos graves.

## Severidade (pontos)
- **Definição:** Pontuação ponderada: 13×mortos + 4×graves + 1×leves.
- **Fórmula:** Σ pontos; média = pontos ÷ acidentes
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** pontos
- **Finalidade:** Ordenar rodovias, municípios e trechos por gravidade acumulada.
- **Limitações:** Pesos são escolha do grupo (inspirada na lógica de UPS), não norma oficial.

## Nível de prioridade
- **Definição:** Alta (≥P90), Atenção (P75–P90), Monitorar (<P75) da severidade (pontos) dentro da lista exibida.
- **Fórmula:** percentis de pontos
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** categoria
- **Finalidade:** Apontar onde investigar primeiro.
- **Limitações:** Critério relativo: muda com os filtros; indica onde investigar, não prova causa.

## Principal causa registrada
- **Definição:** Causa com mais acidentes (também mostrada sem 'Outras').
- **Fórmula:** moda de causa_acidente
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** categoria
- **Finalidade:** Direcionar campanhas.
- **Limitações:** 'Outras' é genérica e concentra ~26% dos registros.

## Estado com mais ocorrências
- **Definição:** UF com maior contagem de acidentes.
- **Fórmula:** moda de uf
- **Fonte:** datatran2016_tratada (MySQL ou CSV)
- **Unidade:** UF
- **Finalidade:** Localizar o maior volume.
- **Limitações:** Volume reflete também tamanho da malha e tráfego.
