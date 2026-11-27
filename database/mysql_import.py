"""Cria a tabela (database/schema.sql) e importa o CSV tratado para o MySQL.

Uso (na raiz do projeto, com o .env preenchido):
    python database/mysql_import.py            # cria o banco/tabela se preciso e importa
Cuidado: schema.sql recria (DROP TABLE) a tabela 'acidentes'.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd  # noqa: E402
from sqlalchemy import text  # noqa: E402

from src import config  # noqa: E402
from src.data_loader import criar_engine, ler_csv  # noqa: E402


def _comandos(sql: str) -> list[str]:
    limpo = "\n".join(l for l in sql.splitlines() if not l.strip().startswith("--"))
    return [c.strip() for c in limpo.split(";") if c.strip()]


def main() -> None:
    cfg = config.obter_config_db()
    if not config.db_configurado(cfg):
        sys.exit("Defina DB_HOST, DB_USER, DB_PASSWORD e DB_NAME no .env (veja .env.example).")
    banco = cfg["database"]

    with criar_engine(cfg, com_banco=False).begin() as con:
        con.execute(text(f"CREATE DATABASE IF NOT EXISTS `{banco}` CHARACTER SET utf8mb4"))

    engine = criar_engine(cfg)
    sql = (Path(__file__).parent / "schema.sql").read_text(encoding="utf-8")
    with engine.begin() as con:
        for cmd in _comandos(sql):
            if cmd.upper().startswith(("CREATE DATABASE", "USE ")):
                continue  # o banco já foi criado/selecionado pela conexão
            con.execute(text(cmd))

    df = ler_csv()
    df["data_inversa"] = pd.to_datetime(df["data_inversa"]).dt.date
    df = df.astype(object).where(df.notna(), None)
    total = len(df)
    with engine.begin() as con:
        for ini in range(0, total, 5000):
            df.iloc[ini:ini + 5000].to_sql("acidentes", con, if_exists="append", index=False, method="multi")
            print(f"  {min(ini + 5000, total)}/{total}")
    with engine.connect() as con:
        n = con.execute(text("SELECT COUNT(*) FROM acidentes")).scalar()
    print(f"Concluído: {n} registros em {banco}.acidentes (CSV: {total}).")


if __name__ == "__main__":
    main()
