-- Esquema da tabela de acidentes (base tratada datatran2016_tratada.csv).
-- Use este arquivo se ainda não montou o seu banco; se já montou, basta que a tabela/consulta
-- devolva as colunas abaixo (nomes iguais ao CSV) — veja documentacao/dicionario_dados.md.
CREATE DATABASE IF NOT EXISTS datatran2016 CHARACTER SET utf8mb4;
USE datatran2016;

DROP TABLE IF EXISTS acidentes;
CREATE TABLE acidentes (
  id                            BIGINT       NOT NULL,
  data_inversa                  DATE         NOT NULL,
  dia_semana                    VARCHAR(10)  NOT NULL,
  horario                       TIME         NULL,
  uf                            CHAR(2)      NOT NULL,
  br                            SMALLINT     NULL,
  km                            DECIMAL(8,1) NULL,
  municipio                     VARCHAR(80)  NOT NULL,
  causa_acidente                VARCHAR(60)  NOT NULL,
  tipo_acidente                 VARCHAR(80)  NOT NULL,
  classificacao_acidente        VARCHAR(30)  NULL,
  fase_dia                      VARCHAR(20)  NULL,
  sentido_via                   VARCHAR(15)  NULL,
  condicao_metereologica        VARCHAR(25)  NULL,
  tipo_pista                    VARCHAR(15)  NULL,
  tracado_via                   VARCHAR(15)  NULL,
  uso_solo                      VARCHAR(10)  NULL,
  pessoas                       SMALLINT UNSIGNED NOT NULL,
  mortos                        SMALLINT UNSIGNED NOT NULL,
  feridos_leves                 SMALLINT UNSIGNED NOT NULL,
  feridos_graves                SMALLINT UNSIGNED NOT NULL,
  ilesos                        SMALLINT UNSIGNED NOT NULL,
  ignorados                     SMALLINT UNSIGNED NOT NULL,
  feridos                       SMALLINT UNSIGNED NOT NULL,
  veiculos                      SMALLINT UNSIGNED NOT NULL,
  linha_origem                  INT          NULL,
  alerta_id_duplicado           TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_br_invalida            TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_soma_pessoas           TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_feridos_inconsistentes TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_dia_semana_corrigido   TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_pessoas_extremas       TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_veiculos_extremos      TINYINT(1)   NOT NULL DEFAULT 0,
  alerta_km_extremo             TINYINT(1)   NOT NULL DEFAULT 0,
  PRIMARY KEY (id),
  KEY idx_data (data_inversa),
  KEY idx_uf_br (uf, br),
  KEY idx_municipio (municipio),
  KEY idx_causa (causa_acidente)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
