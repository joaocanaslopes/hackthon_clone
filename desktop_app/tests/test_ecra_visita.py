from PIL import Image
from PySide6.QtCore import Qt

from eucanutri_app.chave.motor import MotorIndisponivel
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.fotos import nova_visita
from eucanutri_app.ui.ecra_visita import EcraVisita


class ClassificadorFalso:
    def classificar(self, caminho):
        return {"B": 0.05, "K": 0.05, "N": 0.1, "P": 0.7, "normal": 0.05, "não nutricional": 0.05}


def _ecra(qtbot, tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    visita = nova_visita("p1", {"id_parcela": "p1"}, "Ana")
    arm.guardar_visita(visita, "rascunho")
    ecra = EcraVisita(arm, ClassificadorFalso(), MotorIndisponivel(), pasta_fotos=tmp_path / "fotos")
    qtbot.addWidget(ecra)
    ecra.abrir(visita["id_visita_verif_carencia"])
    return ecra, arm, visita["id_visita_verif_carencia"]


def test_rascunho_guardado_em_cada_passo(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    qtbot.mouseClick(ecra.botao_seguinte, Qt.LeftButton)  # -> Contexto e despiste
    ecra.campos["evid_seca"].setCurrentText("Sim")
    qtbot.mouseClick(ecra.botao_seguinte, Qt.LeftButton)  # -> Sintomas
    guardada = arm.visita(id_visita)
    assert guardada["evid_seca"] == "Sim" and guardada["_estado"] == "rascunho"
    ecra.campos["observacoes"].setPlainText("folhas velhas amarelas")
    qtbot.mouseClick(ecra.botao_anterior, Qt.LeftButton)
    assert arm.visita(id_visita)["observacoes"] == "folhas velhas amarelas"


def test_reabrir_rascunho_repoe_valores(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    visita = arm.visita(id_visita)
    visita["evid_geada"] = "Sim"
    arm.guardar_visita(visita, "rascunho")
    ecra.abrir(id_visita)
    assert ecra.campos["evid_geada"].currentText() == "Sim"


def test_foto_classificada_guarda_probabilidades(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    imagem = tmp_path / "folha.jpg"
    Image.new("RGB", (20, 20)).save(imagem)
    ecra.adicionar_foto(imagem)
    qtbot.waitUntil(lambda: arm.visita(id_visita).get("_imagem") is not None, timeout=5000)
    assert arm.visita(id_visita)["_imagem"]["P"] == 0.7
    assert len(arm.fotos_da_visita(id_visita)) == 1


def test_concluir_marca_pendente(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    with qtbot.waitSignal(ecra.concluida) as sinal:
        qtbot.mouseClick(ecra.botao_concluir, Qt.LeftButton)
    assert sinal.args == [id_visita]
    assert arm.visita(id_visita)["_estado"] == "pendente"


def test_classificacao_vai_para_a_visita_certa(qtbot, tmp_path):
    ecra, arm, id_a = _ecra(qtbot, tmp_path)
    outra = nova_visita("p1", {"id_parcela": "p1"}, "Ana")
    arm.guardar_visita(outra, "rascunho")
    ecra.abrir(outra["id_visita_verif_carencia"])
    ecra._classificada("f1", {"P": 0.9}, id_a)
    assert arm.visita(id_a)["_imagem"] == {"P": 0.9}
    assert arm.visita(id_a)["_estado"] == "rascunho"
    assert arm.visita(outra["id_visita_verif_carencia"]).get("_imagem") is None


def test_ficheiro_invalido_nao_fica_na_visita(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    ficheiro = tmp_path / "nota.jpg"
    ficheiro.write_text("não é imagem")
    ecra.adicionar_foto(ficheiro)
    assert arm.fotos_da_visita(id_visita) == []
    assert "não suportado" in ecra.estado_classificacao.text()


def test_sair_do_ecra_guarda_o_rascunho(qtbot, tmp_path):
    ecra, arm, id_visita = _ecra(qtbot, tmp_path)
    ecra.show()
    ecra.campos["clone"].setText("CL-7")
    ecra.hide()
    assert arm.visita(id_visita)["clone"] == "CL-7"
