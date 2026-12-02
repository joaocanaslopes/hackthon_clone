from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.enviar import ResultadoEnvio
from eucanutri_app.ui.ecra_sincronizacao import EcraSincronizacao


def _ecra(qtbot, tmp_path, resultado, expiradas=None):
    arm = Armazenamento(tmp_path / "t.db")
    arm.guardar_visita({"id_visita_verif_carencia": "v1"}, "pendente")
    ecra = EcraSincronizacao(arm, sincronizar=lambda: resultado,
                             ao_sessao_expirada=(lambda: expiradas.append(1)) if expiradas is not None else (lambda: None))
    qtbot.addWidget(ecra)
    return ecra


def test_mostra_pendentes(qtbot, tmp_path):
    ecra = _ecra(qtbot, tmp_path, ResultadoEnvio())
    assert "1 visita(s) por enviar" in ecra.rotulo_pendentes.text()


def test_sincronizar_mostra_falhas(qtbot, tmp_path):
    ecra = _ecra(qtbot, tmp_path, ResultadoEnvio(0, [("v1", "rede caiu")], False))
    ecra.botao.click()
    qtbot.waitUntil(lambda: "v1" in ecra.rotulo_resultado.text(), timeout=5000)
    assert "rede caiu" in ecra.rotulo_resultado.text()


def test_sessao_expirada_abre_login(qtbot, tmp_path):
    expiradas = []
    ecra = _ecra(qtbot, tmp_path, ResultadoEnvio(0, [], True), expiradas)
    ecra.botao.click()
    qtbot.waitUntil(lambda: expiradas == [1], timeout=5000)


def test_erro_inesperado_e_mostrado(qtbot, tmp_path):
    arm = Armazenamento(tmp_path / "t.db")

    def falha():
        raise RuntimeError("sem ligação")

    ecra = EcraSincronizacao(arm, sincronizar=falha, ao_sessao_expirada=lambda: None)
    qtbot.addWidget(ecra)
    ecra.botao.click()
    qtbot.waitUntil(lambda: "sem ligação" in ecra.rotulo_resultado.text(), timeout=5000)
    assert ecra.botao.isEnabled()
