import keyring
import pytest
from keyring.backend import KeyringBackend

from eucanutri_app.sync.cliente import Sessao
from eucanutri_app.sync.sessao import GuardaSessao


class Memoria(KeyringBackend):
    priority = 1

    def __init__(self):
        self.dados = {}

    def get_password(self, servico, nome):
        return self.dados.get((servico, nome))

    def set_password(self, servico, nome, valor):
        self.dados[(servico, nome)] = valor

    def delete_password(self, servico, nome):
        self.dados.pop((servico, nome), None)


@pytest.fixture
def memoria():
    anterior = keyring.get_keyring()
    keyring.set_keyring(Memoria())
    yield
    keyring.set_keyring(anterior)


def test_guarda_sessao_ida_e_volta(memoria):
    guarda = GuardaSessao()
    assert guarda.carregar() is None
    sessao = Sessao("a", "r", "u1", "Ana", 99)
    guarda.guardar(sessao)
    assert guarda.carregar() == sessao
    guarda.apagar()
    assert guarda.carregar() is None
