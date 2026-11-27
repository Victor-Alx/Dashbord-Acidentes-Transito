# Dicionário de dados

Colunas esperadas na tabela/consulta do MySQL (mesmos nomes do CSV `datatran2016_tratada.csv`).

| Coluna | Tipo | Descrição |
|---|---|---|
| id | inteiro | Identificador do acidente na PRF. |
| data_inversa | data | Data da ocorrência (AAAA-MM-DD). |
| dia_semana | texto | Dia da semana (validado contra a data). |
| horario | hora | Horário da ocorrência (HH:MM:SS). |
| uf | texto(2) | Unidade da Federação. |
| br | inteiro | Número da rodovia federal (BR). |
| km | decimal | Quilômetro da rodovia onde ocorreu. |
| municipio | texto | Município da ocorrência. |
| causa_acidente | texto | Causa principal registrada (inclui 'Outras', genérica). |
| tipo_acidente | texto | Tipo do acidente (colisão frontal, saída de pista...). |
| classificacao_acidente | texto | Sem vítimas / com feridos / com mortos / ignorado. |
| fase_dia | texto | Amanhecer, pleno dia, anoitecer, plena noite. |
| sentido_via | texto | Crescente ou decrescente. |
| condicao_metereologica | texto | Condição do tempo (grafia original da PRF). |
| tipo_pista | texto | Simples, dupla ou múltipla. |
| tracado_via | texto | Reta, curva ou cruzamento. |
| uso_solo | texto | Rural ou urbano. |
| pessoas | inteiro | Pessoas envolvidas (mortos+feridos+ilesos+ignorados). |
| mortos | inteiro | Pessoas mortas. |
| feridos_leves | inteiro | Feridos leves. |
| feridos_graves | inteiro | Feridos graves. |
| ilesos | inteiro | Pessoas ilesas. |
| ignorados | inteiro | Pessoas com estado ignorado. |
| feridos | inteiro | Feridos leves + graves. |
| veiculos | inteiro | Veículos envolvidos. |
| linha_origem | inteiro | Linha no arquivo bruto (rastreabilidade bronze → prata). |
| alerta_* | 0/1 | Sinalizadores de qualidade criados no tratamento (duplicidade, BR inválida, soma de pessoas, extremos...). |
| — derivadas (criadas ao carregar) — |  |  |
| data, mes, mes_nome, hora, tipo_dia, regiao | vários | Colunas de tempo e região derivadas. |
| rodovia, rodovia_uf, municipio_uf | texto | Identificadores legíveis (ex.: 'BR-101 · SC'). |
| acidente_fatal, pontos_severidade | inteiro | 1 se mortos>0; 13×mortos + 4×graves + 1×leves. |
