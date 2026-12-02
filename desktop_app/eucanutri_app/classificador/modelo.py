"""Offline leaf classifier: EfficientNet-B0 trained by the team (6 classes)."""
import sys
from pathlib import Path

from PIL import Image, UnidentifiedImageError

CLASSES = ["B", "K", "N", "P", "normal", "não nutricional"]  # torchvision ImageFolder order used in training
MEDIA = [0.485, 0.456, 0.406]
DESVIO = [0.229, 0.224, 0.225]


class FormatoNaoSuportado(Exception):
    """The file is not an image Pillow can open."""


def caminho_pesos_padrao() -> Path:
    if getattr(sys, "frozen", False):
        # PyInstaller 6 puts data files in _internal/, exposed as sys._MEIPASS.
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent)) / "modelos" / "efficientnet_eucalipto.pth"
    return Path(__file__).resolve().parents[3] / "models" / "pesos-treino" / "pesos-treino-1" / "efficientnet_eucalipto.pth"


class Classificador:
    def __init__(self, caminho_pesos: Path):
        self._caminho = caminho_pesos
        self._modelo = None
        self._transformar = None

    def _carregar(self):
        import torch
        from torchvision import models, transforms

        torch.set_num_threads(4)
        modelo = models.efficientnet_b0(weights=None)
        modelo.classifier[1] = torch.nn.Linear(1280, len(CLASSES))
        modelo.load_state_dict(torch.load(self._caminho, map_location="cpu", weights_only=True))
        self._modelo = modelo.eval()
        self._transformar = transforms.Compose([
            transforms.Resize((224, 224)), transforms.ToTensor(), transforms.Normalize(MEDIA, DESVIO),
        ])

    def classificar(self, caminho_imagem: Path) -> dict[str, float]:
        import torch

        try:
            imagem = Image.open(caminho_imagem).convert("RGB")
        except (UnidentifiedImageError, OSError) as erro:
            raise FormatoNaoSuportado(str(caminho_imagem)) from erro
        if self._modelo is None:
            self._carregar()
        with torch.no_grad():
            probs = torch.softmax(self._modelo(self._transformar(imagem).unsqueeze(0)), dim=1)[0]
        return {classe: float(p) for classe, p in zip(CLASSES, probs)}
