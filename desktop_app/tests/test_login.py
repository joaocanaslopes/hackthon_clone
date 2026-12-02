import httpx
from PySide6.QtCore import Qt

from eucanutri_app.sync.cliente import SemRede, Sessao
from eucanutri_app.ui.login import DialogoLogin


class ClienteLogin:
    def __init__(self, resposta):
        self.resposta = resposta

    def entrar(self, email, senha):
        if isinstance(self.resposta, Exception):
            raise self.resposta
        return self.resposta


def _dialogo(qtbot, resposta):
    dialogo = DialogoLogin(ClienteLogin(resposta))
    qtbot.addWidget(dialogo)
    dialogo.email.setText("ana@raiz.pt")
    dialogo.senha.setText("x")
    return dialogo


def test_login_certo_emite_sessao(qtbot):
    sessao = Sessao("a", "r", "u", "Ana", 0)
    dialogo = _dialogo(qtbot, sessao)
    with qtbot.waitSignal(dialogo.sessao_obtida) as sinal:
        qtbot.mouseClick(dialogo.botao, Qt.LeftButton)
    assert sinal.args == [sessao]


def test_login_sem_rede_mostra_mensagem(qtbot):
    dialogo = _dialogo(qtbot, SemRede("x"))
    qtbot.mouseClick(dialogo.botao, Qt.LeftButton)
    assert "Sem ligação" in dialogo.erro.text()


def test_login_errado_mostra_mensagem(qtbot):
    pedido = httpx.Request("POST", "https://x")
    erro = httpx.HTTPStatusError("400", request=pedido, response=httpx.Response(400, request=pedido))
    dialogo = _dialogo(qtbot, erro)
    qtbot.mouseClick(dialogo.botao, Qt.LeftButton)
    assert dialogo.erro.text() == "Email ou palavra-passe incorretos."
