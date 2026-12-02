from pathlib import Path

import pytest

torch = pytest.importorskip("torch")
from PIL import Image

from eucanutri_app.classificador.modelo import CLASSES, Classificador, FormatoNaoSuportado, caminho_pesos_padrao

pytestmark = pytest.mark.modelo


@pytest.fixture(scope="module")
def classificador():
    return Classificador(caminho_pesos_padrao())


def test_probabilidades_somam_um_e_tem_seis_classes(classificador, tmp_path):
    imagem = tmp_path / "folha.jpg"
    Image.new("RGB", (300, 200), (90, 140, 60)).save(imagem)
    probs = classificador.classificar(imagem)
    assert list(probs) == CLASSES
    assert abs(sum(probs.values()) - 1) < 1e-5


def test_classificar_png(classificador, tmp_path):
    imagem = tmp_path / "folha.png"
    Image.new("RGBA", (64, 64), (200, 30, 30, 128)).save(imagem)
    assert len(classificador.classificar(imagem)) == 6


def test_pesos_no_executavel_vem_da_pasta_de_dados(monkeypatch, tmp_path):
    import sys

    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "_MEIPASS", str(tmp_path), raising=False)
    assert caminho_pesos_padrao() == tmp_path / "modelos" / "efficientnet_eucalipto.pth"


def test_ficheiro_invalido_da_formato_nao_suportado(classificador, tmp_path):
    ficheiro = tmp_path / "nota.jpg"
    ficheiro.write_text("isto não é uma imagem")
    with pytest.raises(FormatoNaoSuportado):
        classificador.classificar(ficheiro)
