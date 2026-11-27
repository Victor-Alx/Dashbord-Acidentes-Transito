"""Executa as funções test_* quando o pytest não está instalado (uso em ambientes restritos)."""
import importlib, sys, traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
ok = falhas = 0
for nome in ["test_etl", "test_indicadores", "test_filtros"]:
    mod = importlib.import_module(f"testes.{nome}")
    for fn in [getattr(mod, n) for n in dir(mod) if n.startswith("test_")]:
        try:
            fn(); ok += 1; print("PASSOU ", nome, fn.__name__)
        except Exception:
            falhas += 1; print("FALHOU ", nome, fn.__name__); traceback.print_exc()
print(f"\n{ok} passaram, {falhas} falharam")
sys.exit(1 if falhas else 0)
