from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.cliente import SessaoExpirada, Sessao
from eucanutri_app.sync.orquestrar import sincronizar
from tests.fakes import SESSAO, ClienteFalso

NOVA = Sessao("tok2", "ref2", "u1", "Ana", 0)


class GuardaFalsa:
    def __init__(self, sessao):
        self.sessao = sessao

    def carregar(self):
        return self.sessao

    def guardar(self, sessao):
        self.sessao = sessao


class ClienteRenovavel(ClienteFalso):
    def __init__(self, renova=True):
        super().__init__({("rpc", "contexto_parcela"): [{"codigo": "CE01", "estado": "dados_insuficientes"}]})
        self.renova = renova
        self.sessoes = []

    def inserir_ou_atualizar(self, tabela, linhas, sessao, chave):
        self.sessoes.append(sessao.access_token)
        if sessao.access_token == "tok":
            raise SessaoExpirada()
        super().inserir_ou_atualizar(tabela, linhas, sessao, chave)

    def renovar(self, refresh_token):
        if not self.renova:
            raise SessaoExpirada()
        return NOVA


def _arm(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    arm.guardar_visita({"id_visita_verif_carencia": "v1", "id_parcela": "p1", "dt_visita": "2026-12-02T09:00:00"}, "pendente")
    return arm


def test_renova_sessao_expirada_e_reenvia(tmp_path):
    arm, guarda = _arm(tmp_path), GuardaFalsa(SESSAO)
    resultado = sincronizar(ClienteRenovavel(), guarda, arm)
    assert resultado.enviadas == 1 and not resultado.sessao_expirada
    assert guarda.sessao == NOVA
    assert arm.visita("v1")["_estado"] == "enviada"


def test_renovacao_falhada_pede_login(tmp_path):
    arm = _arm(tmp_path)
    resultado = sincronizar(ClienteRenovavel(renova=False), GuardaFalsa(SESSAO), arm)
    assert resultado.sessao_expirada
    assert arm.visita("v1")["_estado"] == "pendente"


def test_sem_sessao_pede_login(tmp_path):
    assert sincronizar(ClienteRenovavel(), GuardaFalsa(None), _arm(tmp_path)).sessao_expirada


def test_descarrega_e_atualiza_contexto_das_visitas_enviadas(tmp_path):
    arm = _arm(tmp_path)
    cliente = ClienteRenovavel()
    sincronizar(cliente, GuardaFalsa(NOVA), arm)
    assert arm.meta("ultima_atualizacao") is not None
    assert ("rpc", "contexto_parcela", {"id_parcela": "p1", "data_observacao": "2026-12-02"}) in cliente.chamadas


def test_fila_vazia_com_sessao_expirada_renova_antes_de_descarregar(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    guarda = GuardaFalsa(SESSAO)

    class ClienteExpirado(ClienteRenovavel):
        def selecionar(self, tabela, sessao, esquema="eucanutri", colunas="*"):
            if sessao.access_token == "tok":
                raise SessaoExpirada()
            return super().selecionar(tabela, sessao, esquema, colunas)

    resultado = sincronizar(ClienteExpirado(), guarda, arm)
    assert not resultado.sessao_expirada
    assert guarda.sessao == NOVA and arm.meta("ultima_atualizacao") is not None


def test_fila_vazia_com_renovacao_falhada_pede_login(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")

    class ClienteExpirado(ClienteRenovavel):
        def selecionar(self, tabela, sessao, esquema="eucanutri", colunas="*"):
            raise SessaoExpirada()

    assert sincronizar(ClienteExpirado(renova=False), GuardaFalsa(SESSAO), arm).sessao_expirada
