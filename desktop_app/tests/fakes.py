"""Test doubles shared by the sync tests."""
from eucanutri_app.sync.cliente import Sessao

SESSAO = Sessao("tok", "ref", "u1", "Ana", 0)


class ClienteFalso:
    def __init__(self, tabelas=None):
        self.tabelas = tabelas or {}
        self.chamadas = []
        self.falhar = {}  # nome da operação -> lista de exceções a lançar por ordem

    def _talvez_falhar(self, operacao):
        fila = self.falhar.get(operacao)
        if fila:
            raise fila.pop(0)

    def selecionar(self, tabela, sessao, esquema="eucanutri", colunas="*"):
        self.chamadas.append(("selecionar", tabela))
        self._talvez_falhar(("selecionar", tabela))
        return list(self.tabelas.get(tabela, []))

    def inserir_ou_atualizar(self, tabela, linhas, sessao, chave):
        self.chamadas.append(("inserir", tabela, linhas))
        self._talvez_falhar(("inserir", tabela))

    def rpc(self, funcao, args, sessao, esquema="public"):
        self.chamadas.append(("rpc", funcao, args))
        self._talvez_falhar(("rpc", funcao))
        return self.tabelas.get(("rpc", funcao), [])

    def enviar_ficheiro(self, bucket, caminho, dados, tipo, sessao):
        self.chamadas.append(("ficheiro", bucket, caminho))
        self._talvez_falhar(("ficheiro",))
