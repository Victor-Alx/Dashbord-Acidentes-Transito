"""Teste de fumaça da interface com o recurso oficial de testes do Streamlit (AppTest).
Requer o Streamlit instalado e o CSV em dados/prata/. Execute: pytest testes/test_app_smoke.py"""
from streamlit.testing.v1 import AppTest


def test_app_abre_sem_excecoes():
    at = AppTest.from_file("app.py", default_timeout=120).run()
    assert not at.exception
