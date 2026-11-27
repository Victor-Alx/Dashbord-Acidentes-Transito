"""Baixa a malha das UFs do IBGE para assets/geojson/brasil_uf.geojson (necessita Internet)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import mapas  # noqa: E402

if __name__ == "__main__":
    gj = mapas.carregar_geojson()
    print("OK: malha carregada." if gj else "Falhou: sem Internet ou formato inesperado.")
