from eucanutri_app.chave.motor import MotorIndisponivel
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.ui.ecra_visitas import EcraVisitas


def _ecra(qtbot, tmp_path, editadas=None):
    arm = Armazenamento(tmp_path / "t.db")
    arm.substituir_tabela("parcelas_talhoes", [{"id_parcela": "p1", "dcr_ext_14": "CAFEDE", "cod_talhao": "T038"}], "id_parcela")
    arm.substituir_tabela("visitas_verif_carencia", [{"id_visita_verif_carencia": "q1", "id_parcela": "p1",
                                                      "dt_visita": "2026-11-20T10:00:00", "responsavel_registo": "João"}],
                          "id_visita_verif_carencia")
    arm.guardar_visita({"id_visita_verif_carencia": "v1", "id_parcela": "p1", "dt_visita": "2026-12-02T09:00:00",
                        "responsavel_registo": "Ana", "evid_seca": "Sim"}, "pendente")
    ecra = EcraVisitas(arm, MotorIndisponivel(), ao_editar=(editadas.append if editadas is not None else lambda _: None))
    qtbot.addWidget(ecra)
    return ecra


def _selecionar(ecra, id_visita):
    for i in range(ecra.lista.count()):
        if ecra.lista.item(i).data(256) == id_visita:
            ecra.lista.setCurrentRow(i)
            return ecra.lista.item(i)
    raise AssertionError(id_visita)


def test_visitas_qfield_sao_so_leitura(qtbot, tmp_path):
    ecra = _ecra(qtbot, tmp_path)
    assert ecra.lista.count() == 2
    item = _selecionar(ecra, "q1")
    assert "QField" in item.text()
    assert not ecra.botao_editar.isEnabled()
    item = _selecionar(ecra, "v1")
    assert "pendente" in item.text()
    assert ecra.botao_editar.isEnabled()


def test_relatorio_aparece_ao_selecionar(qtbot, tmp_path):
    ecra = _ecra(qtbot, tmp_path)
    _selecionar(ecra, "v1")
    texto = ecra.vista.toPlainText()
    assert "Evidência de seca observada no campo" in texto
    assert "Resultado da chave: pendente" in texto


def test_exportar_pdf_cria_ficheiro(qtbot, tmp_path):
    ecra = _ecra(qtbot, tmp_path)
    _selecionar(ecra, "v1")
    assert ecra.exportar_pdf(tmp_path / "r.pdf").exists()


def test_editar_chama_callback(qtbot, tmp_path):
    editadas = []
    ecra = _ecra(qtbot, tmp_path, editadas)
    _selecionar(ecra, "v1")
    ecra.botao_editar.click()
    assert editadas == ["v1"]
