"""Draw the EucaNutri icon (a white eucalyptus leaf on the app's green) as .ico and .png.

    .venv/Scripts/python ferramentas/criar_icone.py
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw

PASTA = Path(__file__).resolve().parents[1] / "eucanutri_app" / "ui"
VERDE, VERDE_ESCURO, BRANCO = (46, 107, 63), (31, 74, 43), (255, 255, 255)
LADO = 1024  # drawn large, then scaled down for each icon size


def _folha(centro, comprimento, largura, angulo):
    """A eucalyptus leaf: long, narrow and slightly curved (lanceolate)."""
    pontos = []
    for i in range(121):
        t = i / 120 * 2 * math.pi
        x = math.cos(t) * comprimento / 2
        y = math.sin(t) * largura / 2 * (1 - 0.35 * math.cos(t))  # narrower towards the tip
        y += 0.12 * largura * (x / (comprimento / 2)) ** 2  # gentle curve
        ca, sa = math.cos(angulo), math.sin(angulo)
        pontos.append((centro[0] + x * ca - y * sa, centro[1] + x * sa + y * ca))
    return pontos


def desenhar() -> Image.Image:
    imagem = Image.new("RGBA", (LADO, LADO), (0, 0, 0, 0))
    d = ImageDraw.Draw(imagem)
    d.rounded_rectangle([0, 0, LADO - 1, LADO - 1], radius=220, fill=VERDE)
    angulo = math.radians(-40)
    centro = (LADO * 0.52, LADO * 0.50)
    d.polygon(_folha(centro, LADO * 0.78, LADO * 0.30, angulo), fill=BRANCO)
    # midrib and petiole
    ca, sa = math.cos(angulo), math.sin(angulo)
    meia = LADO * 0.39
    inicio = (centro[0] - meia * ca, centro[1] - meia * sa)
    fim = (centro[0] + meia * 0.85 * ca, centro[1] + meia * 0.85 * sa)
    d.line([inicio, fim], fill=VERDE_ESCURO, width=int(LADO * 0.028))
    pe = (inicio[0] - LADO * 0.09 * ca, inicio[1] - LADO * 0.09 * sa)
    d.line([pe, inicio], fill=BRANCO, width=int(LADO * 0.035))
    return imagem


def main() -> None:
    imagem = desenhar()
    imagem.resize((256, 256), Image.LANCZOS).save(PASTA / "icone.png")
    imagem.save(PASTA / "icone.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print(PASTA / "icone.ico")


if __name__ == "__main__":
    main()
