# ViaSegura · Dashboard Inteligente de Segurança Rodoviária (PRF 2016)

Python + Pandas + Streamlit + MySQL. Protótipo acadêmico com dados históricos de 2016 (sem tempo real).

## Instalação (Windows)
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Sem configurar nada, o app usa `dados/prata/datatran2016_tratada.csv`.

## Conectando ao seu MySQL
1. Copie `.env.example` para `.env` e preencha `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_TABLE`.
2. **Já montou o banco?** Basta a tabela (ou view) ter as colunas de `documentacao/dicionario_dados.md`. Se o seu modelo for outro (ex.: estrela), use `DB_QUERY=SELECT ... JOIN ...` devolvendo essas colunas.
3. **Ainda não montou?** `python database/mysql_import.py` cria `database/schema.sql` e importa o CSV (recria a tabela `acidentes`).
4. No app: barra lateral → ⚙️ Fonte dos dados (Automática tenta MySQL e cai para o CSV com aviso).
Alternativa ao `.env`: `.streamlit/secrets.toml` com seção `[mysql]` (host, port, user, password, database, table).

## Outros comandos
- Mapa coroplético: `python scripts/baixar_geojson.py` (baixa a malha do IBGE; sem ela o app usa um mapa em grade).
- ETL prata → ouro: `python -m src.etl`.
- Testes: `pytest` (ou `python scripts/rodar_testes_sem_pytest.py`). Teste de interface: `pytest testes/test_app_smoke.py`.

Documentação em `documentacao/`.
