"""Convert the team's EfficientNet-B0 weights (.pth) to ONNX, so the app runs without PyTorch.

Run once from desktop_app/ (needs torch, torchvision and onnx, which are dev-only):
    .venv/Scripts/python ferramentas/exportar_onnx.py
"""
import sys
from pathlib import Path

import torch
from torchvision import models

PASTA = Path(__file__).resolve().parents[2] / "models" / "pesos-treino" / "pesos-treino-1"
PESOS = PASTA / "efficientnet_eucalipto.pth"
SAIDA = PASTA / "efficientnet_eucalipto.onnx"


def main() -> int:
    modelo = models.efficientnet_b0(weights=None)
    modelo.classifier[1] = torch.nn.Linear(1280, 6)
    modelo.load_state_dict(torch.load(PESOS, map_location="cpu", weights_only=True))
    modelo.eval()
    exemplo = torch.zeros(1, 3, 224, 224)
    torch.onnx.export(modelo, exemplo, str(SAIDA), input_names=["imagem"], output_names=["logits"],
                      opset_version=17, dynamo=False)
    print(f"{SAIDA} ({SAIDA.stat().st_size / 1e6:.1f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
