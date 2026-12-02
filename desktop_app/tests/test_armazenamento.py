from eucanutri_app.dados.armazenamento import Armazenamento


def _arm(tmp_path):
    return Armazenamento(tmp_path / "t.db")


def test_substituir_tabela_remove_linhas_antigas(tmp_path):
    arm = _arm(tmp_path)
    arm.substituir_tabela("parcelas_talhoes", [{"id_parcela": "a"}, {"id_parcela": "b"}], "id_parcela")
    arm.substituir_tabela("parcelas_talhoes", [{"id_parcela": "c"}], "id_parcela")
    assert arm.linhas("parcelas_talhoes") == [{"id_parcela": "c"}]


def test_linhas_filtra_por_campo(tmp_path):
    arm = _arm(tmp_path)
    arm.substituir_tabela("analises_folhas", [
        {"id_amostra_folha": 1, "id_parcela": "X"},
        {"id_amostra_folha": 2, "id_parcela": "Y"},
    ], "id_amostra_folha")
    assert [l["id_amostra_folha"] for l in arm.linhas("analises_folhas", id_parcela="X")] == [1]


def test_visita_upsert_mantem_um_registo(tmp_path):
    arm = _arm(tmp_path)
    arm.guardar_visita({"id_visita_verif_carencia": "v1", "observacoes": "a"}, "rascunho")
    arm.guardar_visita({"id_visita_verif_carencia": "v1", "observacoes": "b"}, "pendente")
    visitas = arm.visitas()
    assert len(visitas) == 1
    assert visitas[0]["observacoes"] == "b"
    assert visitas[0]["_estado"] == "pendente"
    assert arm.visita("v1")["observacoes"] == "b"
    assert arm.visita("nao") is None


def test_visitas_por_estado(tmp_path):
    arm = _arm(tmp_path)
    arm.guardar_visita({"id_visita_verif_carencia": "v1"}, "rascunho")
    arm.guardar_visita({"id_visita_verif_carencia": "v2"}, "pendente")
    assert [v["id_visita_verif_carencia"] for v in arm.visitas("pendente")] == ["v2"]


def test_fotos_da_visita(tmp_path):
    arm = _arm(tmp_path)
    ficheiro = tmp_path / "f.jpg"
    arm.guardar_foto({"id_foto": "f1", "id_visita_verif_carencia": "v1"}, ficheiro, "pendente")
    arm.guardar_foto({"id_foto": "f2", "id_visita_verif_carencia": "v2"}, ficheiro, "pendente")
    arm.marcar_foto("f1", "enviada")
    fotos = arm.fotos_da_visita("v1")
    assert [f["id_foto"] for f in fotos] == ["f1"]
    assert fotos[0]["_estado"] == "enviada"
    assert fotos[0]["_caminho"] == str(ficheiro)


def test_meta(tmp_path):
    arm = _arm(tmp_path)
    assert arm.meta("ultima_atualizacao") is None
    arm.definir_meta("ultima_atualizacao", "2026-12-02")
    assert arm.meta("ultima_atualizacao") == "2026-12-02"
