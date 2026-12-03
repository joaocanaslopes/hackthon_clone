"""Light/dark theme applied as a Qt stylesheet."""
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

VERDE = "#2E6B3F"
# Class colours: all at least 4.5:1 on the card and app backgrounds (readable outdoors). "Média" is a present,
# neutral slate, not the muted grey used for "sem dados".
# "Baixa" is an olive amber, clearly apart from the red of "Muito baixa".
CORES_CLASSE = {"Muito baixa": "#A93226", "Baixa": "#7A5C00", "Média": "#4A5A66", "Alta": "#1E7A45", "Muito alta": "#145C33"}
# Severity cells on the home page cards: (fill, text). Fill strength grows with how far from "Média" the class is.
TINTAS_CLASSE = {"Muito baixa": ("#A93226", "#FFFFFF"), "Baixa": ("#F3E3B0", "#5C4500"),
                 "Média": ("#E8ECEE", "#3D4A54"), "Alta": ("#D6EBDC", "#17613A"),
                 "Muito alta": ("#1E7A45", "#FFFFFF")}
TINTA_SEM_DADOS = ("#F1F2F0", "#5F6B64")
COR_ALERTA = "#A93226"  # in deficiency
COR_BEM = "#1E7A45"  # no deficiency
COR_SUAVE = "#5F6B64"  # missing data

_CLARO = {"@FUNDO@": "#F6F7F5", "@CARTAO@": "#FFFFFF", "@TEXTO@": "#1F2A22", "@SUAVE@": "#5F6B64", "@BORDA@": "#E2E6E1"}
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
