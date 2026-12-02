"""Offline leaf classifier: the team's EfficientNet-B0 (6 classes), run with ONNX Runtime.

The ONNX file is converted from the trained .pth with ferramentas/exportar_onnx.py; a test checks that
both give the same probabilities. Pre-processing matches the training (torchvision Resize on a PIL image).
"""
import sys
import threading
from pathlib import Path

import numpy as np
from PIL import Image, UnidentifiedImageError

CLASSES = ["B", "K", "N", "P", "normal", "não nutricional"]  # torchvision ImageFolder order used in training
MEDIA = np.array([0.485, 0.456, 0.406], dtype=np.float32)
DESVIO = np.array([0.229, 0.224, 0.225], dtype=np.float32)
TAMANHO = 224
NOME_MODELO = "efficientnet_eucalipto.onnx"


class FormatoNaoSuportado(Exception):
    """The file is not an image Pillow can open."""


def caminho_pesos_padrao() -> Path:
    if getattr(sys, "frozen", False):
        # PyInstaller 6 puts data files in _internal/, exposed as sys._MEIPASS.
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "modelos" / NOME_MODELO
    return Path(__file__).resolve().parents[3] / "models" / "pesos-treino" / "pesos-treino-1" / NOME_MODELO


def _preparar(imagem: Image.Image) -> np.ndarray:
    redimensionada = imagem.resize((TAMANHO, TAMANHO), Image.BILINEAR)
    valores = np.asarray(redimensionada, dtype=np.float32) / 255.0
    valores = (valores - MEDIA) / DESVIO
    return valores.transpose(2, 0, 1)[np.newaxis].astype(np.float32)


def _softmax(logits: np.ndarray) -> np.ndarray:
    exp = np.exp(logits - logits.max())
    return exp / exp.sum()


class Classificador:
    def __init__(self, caminho_pesos: Path):
        self._caminho = caminho_pesos
        self._sessao = None
        self._bloqueio = threading.Lock()

    def _carregar(self):
        import onnxruntime

        with self._bloqueio:  # two photos added quickly must not load the model twice
            if self._sessao is None:
                opcoes = onnxruntime.SessionOptions()
                opcoes.intra_op_num_threads = 4
                self._sessao = onnxruntime.InferenceSession(str(self._caminho), opcoes, providers=["CPUExecutionProvider"])
        return self._sessao

    def classificar(self, caminho_imagem: Path) -> dict[str, float]:
        try:
            imagem = Image.open(caminho_imagem).convert("RGB")
        except (UnidentifiedImageError, OSError) as erro:
            raise FormatoNaoSuportado(str(caminho_imagem)) from erro
        sessao = self._sessao or self._carregar()
        logits = sessao.run(None, {sessao.get_inputs()[0].name: _preparar(imagem)})[0][0]
        return {classe: float(p) for classe, p in zip(CLASSES, _softmax(logits))}
