from PIL import Image
from PySide6.QtCore import Qt

from eucanutri_app.ui.ecra_foto import EcraAnalisarFoto
from tests.test_talhao import _arm


class ClassificadorFalso:
    def classificar(self, caminho):
        return {"B": 0.05, "K": 0.05, "N": 0.1, "P": 0.7, "normal": 0.05, "não nutricional": 0.05}


def _ecra(qtbot, tmp_path, guardadas=None):
    arm = _arm(tmp_path)
    arm.substituir_tabela("sintomas_nutrientes", [
        {"id_sintoma": 1, "nutriente": "P", "ordem": 1, "sintoma": "Manchas arroxeadas nas folhas velhas"}], "id_sintoma")
    ecra = EcraAnalisarFoto(arm, ClassificadorFalso(),
                            ao_guardar_em_visita=lambda *a: guardadas.append(a) if guardadas is not None else None)
    qtbot.addWidget(ecra)
    imagem = tmp_path / "folha.jpg"
    Image.new("RGB", (40, 30), (80, 120, 60)).save(imagem)
    return ecra, imagem


def test_analisar_mostra_classe_mais_provavel_e_sintomas(qtbot, tmp_path):
    ecra, imagem = _ecra(qtbot, tmp_path)
    assert not ecra.botao_guardar.isEnabled()
    ecra.analisar(imagem)
    qtbot.waitUntil(lambda: "P" in ecra.resultado.text(), timeout=5000)
    assert "70%" in ecra.resultado.text()
    assert "Manchas arroxeadas" in ecra.sintomas.text()
    assert ecra.barras["P"].value() == 70


def test_guardar_numa_visita_do_talhao_escolhido(qtbot, tmp_path):
    guardadas = []
    ecra, imagem = _ecra(qtbot, tmp_path, guardadas)
    ecra.escolher_talhao("p2")
    ecra.analisar(imagem)
    qtbot.waitUntil(ecra.botao_guardar.isEnabled, timeout=5000)
    qtbot.mouseClick(ecra.botao_guardar, Qt.LeftButton)
    caminho, probabilidades, id_parcela = guardadas[0]
    assert caminho == imagem and probabilidades["P"] == 0.7 and id_parcela == "p2"


def test_ficheiro_que_nao_e_imagem(qtbot, tmp_path):
    ecra, _ = _ecra(qtbot, tmp_path)
    ficheiro = tmp_path / "nota.jpg"
    ficheiro.write_text("texto")
    ecra.analisar(ficheiro)
    qtbot.waitUntil(lambda: "não suportado" in ecra.resultado.text(), timeout=5000)
    assert not ecra.botao_guardar.isEnabled()
