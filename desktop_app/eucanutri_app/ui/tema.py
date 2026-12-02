"""Light/dark theme applied as a Qt stylesheet."""
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

VERDE = "#2E6B3F"
CORES_CLASSE = {"Muito baixa": "#C0392B", "Baixa": "#E67E22", "Média": "#7F8C8D", "Alta": "#27AE60", "Muito alta": "#1E8449"}

_CLARO = {"@FUNDO@": "#F6F7F5", "@CARTAO@": "#FFFFFF", "@TEXTO@": "#1F2A22", "@SUAVE@": "#6B7770", "@BORDA@": "#E2E6E1"}
_ESCURO = {"@FUNDO@": "#16191A", "@CARTAO@": "#202526", "@TEXTO@": "#E7ECE8", "@SUAVE@": "#9AA59E", "@BORDA@": "#323A3B"}


def folha_de_estilo(escuro: bool = False) -> str:
    texto = (Path(__file__).with_name("tema.qss")).read_text(encoding="utf-8")
    for marca, cor in (_ESCURO if escuro else _CLARO).items():
        texto = texto.replace(marca, cor)
    return texto


def aplicar_tema(app: QApplication, escuro: bool = False) -> None:
    app.setStyle("Fusion")
    app.setStyleSheet(folha_de_estilo(escuro))
    # Window and taskbar icon (the .exe icon itself is set in eucanutri.spec).
    app.setWindowIcon(QIcon(str(Path(__file__).with_name("icone.ico"))))
