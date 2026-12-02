import re

from PIL import Image

from eucanutri_app.dominio.fotos import importar_foto, nova_visita


def test_nova_visita_id_no_formato_qfield():
    visita = nova_visita("p1", {"id_parcela": "p1", "clone": "C1", "idade": 2.5}, "Ana")
    assert re.fullmatch(r"visita_carencia_\{[0-9a-f-]{36}\}", visita["id_visita_verif_carencia"])
    assert visita["id_parcela"] == "p1" and visita["responsavel_registo"] == "Ana"
    assert visita["clone"] == "C1" and visita["idade"] == "2.5"
    assert visita["dt_visita"] and visita["chave_versao"] is None


def _jpeg_com_gps(caminho):
    imagem = Image.new("RGB", (40, 30), (80, 120, 60))
    exif = Image.Exif()
    gps = exif.get_ifd(0x8825)
    gps.update({1: "N", 2: (39.0, 30.0, 0.0), 3: "W", 4: (8.0, 15.0, 0.0), 6: 120.0})
    imagem.save(caminho, exif=exif)


def test_foto_com_gps_tem_geom_3763(tmp_path):
    origem = tmp_path / "IMG_1.JPG"
    _jpeg_com_gps(origem)
    foto, destino = importar_foto(origem, "v1", tmp_path / "fotos")
    assert destino.exists() and destino.parent == tmp_path / "fotos"
    assert re.fullmatch(r"foto_visita_\{[0-9a-f-]{36}\}", foto["id_foto"])
    assert foto["id_visita_verif_carencia"] == "v1" and foto["filename"] == "IMG_1.JPG"
    assert foto["geom"].startswith("SRID=3763;POINT(")
    assert foto["latitude"] == "39.5" and foto["longitude"] == "-8.25"
    assert foto["altitude"] == 120.0


def test_foto_sem_gps_tem_geom_nulo(tmp_path):
    origem = tmp_path / "folha.png"
    Image.new("RGB", (20, 20)).save(origem)
    foto, _ = importar_foto(origem, "v1", tmp_path / "fotos")
    assert foto["geom"] is None and foto["latitude"] is None


def test_ficheiro_que_nao_e_imagem_e_recusado_sem_copiar(tmp_path):
    import pytest
    from eucanutri_app.dominio.fotos import FormatoNaoSuportado

    origem = tmp_path / "nota.jpg"
    origem.write_text("não é imagem")
    with pytest.raises(FormatoNaoSuportado):
        importar_foto(origem, "v1", tmp_path / "fotos")
    assert not (tmp_path / "fotos").exists() or not any((tmp_path / "fotos").iterdir())
