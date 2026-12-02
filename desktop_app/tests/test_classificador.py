from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from eucanutri_app.classificador.modelo import CLASSES, Classificador, FormatoNaoSuportado, caminho_pesos_padrao

PTH = Path(__file__).resolve().parents[2] / "models" / "pesos-treino" / "pesos-treino-1" / "efficientnet_eucalipto.pth"


@pytest.fixture(scope="module")
def classificador():
    return Classificador(caminho_pesos_padrao())


def test_modelo_padrao_e_onnx():
    assert caminho_pesos_padrao().suffix == ".onnx"
    assert caminho_pesos_padrao().exists()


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
    assert caminho_pesos_padrao() == tmp_path / "modelos" / "efficientnet_eucalipto.onnx"


def test_ficheiro_invalido_da_formato_nao_suportado(classificador, tmp_path):
    ficheiro = tmp_path / "nota.jpg"
    ficheiro.write_text("isto não é uma imagem")
    with pytest.raises(FormatoNaoSuportado):
        classificador.classificar(ficheiro)


def _imagens_variadas(pasta: Path) -> list[Path]:
    gerador = np.random.default_rng(7)
    imagens = {
        "ruido.jpg": Image.fromarray(gerador.integers(0, 256, (480, 640, 3), dtype=np.uint8)),
        "verde.png": Image.new("RGB", (224, 224), (60, 150, 70)),
        "gradiente.jpg": Image.fromarray(np.tile(np.linspace(0, 255, 800, dtype=np.uint8), (300, 1))).convert("RGB"),
        "pequena.png": Image.fromarray(gerador.integers(0, 256, (50, 90, 3), dtype=np.uint8)),
    }
    caminhos = []
    for nome, imagem in imagens.items():
        imagem.save(pasta / nome)
        caminhos.append(pasta / nome)
    return caminhos


@pytest.mark.modelo
def test_onnx_da_as_mesmas_probabilidades_que_o_pytorch(classificador, tmp_path):
    torch = pytest.importorskip("torch")
    from torchvision import models, transforms

    referencia = models.efficientnet_b0(weights=None)
    referencia.classifier[1] = torch.nn.Linear(1280, 6)
    referencia.load_state_dict(torch.load(PTH, map_location="cpu", weights_only=True))
    referencia.eval()
    transformar = transforms.Compose([transforms.Resize((224, 224)), transforms.ToTensor(),
                                      transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
    for caminho in _imagens_variadas(tmp_path):
        with torch.no_grad():
            esperado = torch.softmax(referencia(transformar(Image.open(caminho).convert("RGB")).unsqueeze(0)), 1)[0].numpy()
        obtido = np.array([classificador.classificar(caminho)[c] for c in CLASSES])
        assert np.abs(obtido - esperado).max() < 1e-4, caminho.name
        assert obtido.argmax() == esperado.argmax(), caminho.name
