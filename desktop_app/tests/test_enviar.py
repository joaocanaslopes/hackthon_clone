from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.cliente import SessaoExpirada, SemRede
from eucanutri_app.sync.enviar import enviar_pendentes
from tests.fakes import SESSAO, ClienteFalso


def _preparar(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    ficheiro = tmp_path / "f1.jpg"
    ficheiro.write_bytes(b"jpg")
    arm.guardar_visita({"id_visita_verif_carencia": "v1", "id_parcela": "p1", "_rotulo": "x"}, "pendente")
    arm.guardar_foto({"id_foto": "f1", "id_visita_verif_carencia": "v1", "filename": "f1.jpg"}, ficheiro, "pendente")
    return arm


def test_envia_visita_fotos_e_contexto_por_ordem(tmp_path):
    arm = _preparar(tmp_path)
    cliente = ClienteFalso()
    resultado = enviar_pendentes(cliente, SESSAO, arm)
    assert resultado.enviadas == 1 and resultado.falhadas == [] and not resultado.sessao_expirada
    tipos = [c[0] if c[0] != "inserir" else ("inserir", c[1]) for c in cliente.chamadas]
    assert tipos == [("inserir", "visitas_verif_carencia"), "ficheiro", ("inserir", "fotos_visitas"), "rpc"]
    assert cliente.chamadas[1][2] == "visitas/u1/f1.jpg"
    assert cliente.chamadas[2][2][0]["photo_path"] == "visitas/u1/f1.jpg"
    assert cliente.chamadas[3][2] == {"p_visita": "v1"}
    assert arm.visita("v1")["_estado"] == "enviada"


def test_upload_retry_after_photo_failure_is_idempotent(tmp_path):
    arm = _preparar(tmp_path)
    cliente = ClienteFalso()
    cliente.falhar[("ficheiro",)] = [SemRede("x")]
    primeiro = enviar_pendentes(cliente, SESSAO, arm)
    assert primeiro.enviadas == 0 and primeiro.falhadas[0][0] == "v1"
    assert arm.visita("v1")["_estado"] == "pendente"
    cliente.chamadas.clear()
    segundo = enviar_pendentes(cliente, SESSAO, arm)
    assert segundo.enviadas == 1
    assert [c[0] for c in cliente.chamadas].count("ficheiro") == 1
    assert arm.visita("v1")["_estado"] == "enviada"
    assert arm.fotos_da_visita("v1")[0]["_estado"] == "enviada"


def test_401_marks_session_expired_and_keeps_queue(tmp_path):
    arm = _preparar(tmp_path)
    cliente = ClienteFalso()
    cliente.falhar[("inserir", "visitas_verif_carencia")] = [SessaoExpirada()]
    resultado = enviar_pendentes(cliente, SESSAO, arm)
    assert resultado.sessao_expirada
    assert arm.visita("v1")["_estado"] == "pendente"


def test_campos_locais_nao_sao_enviados(tmp_path):
    arm = _preparar(tmp_path)
    cliente = ClienteFalso()
    enviar_pendentes(cliente, SESSAO, arm)
    for chamada in cliente.chamadas:
        if chamada[0] == "inserir":
            assert not any(k.startswith("_") for k in chamada[2][0])


def test_rascunhos_nao_sao_enviados(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    arm.guardar_visita({"id_visita_verif_carencia": "v9"}, "rascunho")
    cliente = ClienteFalso()
    assert enviar_pendentes(cliente, SESSAO, arm).enviadas == 0
    assert cliente.chamadas == []


def test_caminho_no_storage_sem_chavetas(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    ficheiro = tmp_path / "x.jpg"
    ficheiro.write_bytes(b"jpg")
    arm.guardar_visita({"id_visita_verif_carencia": "v1"}, "pendente")
    arm.guardar_foto({"id_foto": "foto_visita_{0a1b2c3d-1111-2222-3333-444455556666}", "id_visita_verif_carencia": "v1"}, ficheiro, "pendente")
    cliente = ClienteFalso()
    enviar_pendentes(cliente, SESSAO, arm)
    caminho = next(c[2] for c in cliente.chamadas if c[0] == "ficheiro")
    assert caminho == "visitas/u1/foto_visita_0a1b2c3d-1111-2222-3333-444455556666.jpg"


def test_falha_ao_guardar_contexto_nao_prende_a_visita(tmp_path):
    arm = _preparar(tmp_path)
    cliente = ClienteFalso()
    cliente.falhar[("rpc", "ce_guardar_contexto_visita")] = [RuntimeError("permission denied")]
    resultado = enviar_pendentes(cliente, SESSAO, arm)
    assert resultado.enviadas == 1 and resultado.falhadas == []
    assert arm.visita("v1")["_estado"] == "enviada"


def test_edicao_durante_o_envio_nao_se_perde(tmp_path):
    arm = _preparar(tmp_path)

    class ClienteQueEdita(ClienteFalso):
        def enviar_ficheiro(self, bucket, caminho, dados, tipo, sessao):
            editada = arm.visita("v1")
            editada["observacoes"] = "editada durante o envio"
            arm.guardar_visita(editada, "pendente")
            super().enviar_ficheiro(bucket, caminho, dados, tipo, sessao)

    enviar_pendentes(ClienteQueEdita(), SESSAO, arm)
    visita = arm.visita("v1")
    assert visita["observacoes"] == "editada durante o envio"
    assert visita["_estado"] == "pendente"
