"""Agritech dashboard theme (from the team's Figma Make design): a solid green top bar, a light sidebar, white cards
with thin borders and small radius, green for the primary action and the active place, blue for secondary links."""
from pathlib import Path

from PySide6.QtGui import QFontDatabase, QIcon
from PySide6.QtWidgets import QApplication

_PASTA = Path(__file__).parent

VERDE = "#2E9E57"  # brand: top bar, primary action, active navigation
VERDE_ESCURO = "#1C7840"  # hover, section titles
VERDE_TINTA = "#F1F8F3"  # selected rows, active navigation background
AZUL = "#2778B8"  # secondary buttons and links
TINTA = "#17231D"  # text
COR_SUAVE = "#687771"  # secondary text
FUNDO = "#F6F8F7"  # window canvas
BRANCO = "#FFFFFF"  # cards
BORDA = "#DFE5E1"  # card borders, rules
FILETE = "#E8ECEA"  # row separators
AMBAR = "#C77D24"
AMBAR_TINTA = "#FFF0D8"
FERRUGEM = "#A04C36"  # the report stamp

# Older names still used across the screens: they now point at the green theme.
ROXO, ROXO_ESCURO, ROXO_TINTA = VERDE, VERDE_ESCURO, VERDE_TINTA
CASTANHO = "#FFFFFF"  # stand outlines on the map (white edges, as in the design)
PAPEL = FUNDO

# Map fills by stand state (the design's legend): deficiency, healthy, not analysed.
CLAREIRA = "#E2A043"  # em carência
MATO = "#2F9E55"  # sem carências
AGUA = "#E3EBE6"  # map grid lines
SEM_ANALISE_MAPA = "#C2C6BC"

# Nutrient class scale, the same five steps wherever a lab value appears.
CORES_CLASSE = {"Muito baixa": "#A93535", "Baixa": "#A85C23", "Média": "#55707E", "Alta": "#3E7F2F",
                "Muito alta": "#27794D"}
# (fill, text) for filled class cells.
TINTAS_CLASSE = {"Muito baixa": ("#A93535", "#FFFFFF"), "Baixa": ("#F6D9B0", "#7A4512"),
                 "Média": ("#E3EAEE", "#3E5562"), "Alta": ("#DDF0D2", "#2F6B22"),
                 "Muito alta": ("#27794D", "#FFFFFF")}
TINTA_SEM_DADOS = ("#EEF1EF", "#687771")
COR_ALERTA = "#A85C23"  # in deficiency (amber-rust, as the design's warning badges)
COR_BEM = "#287B48"  # no deficiency

LETRA = "Segoe UI"  # Windows' own sans, closest to the design's Inter without shipping another font
LETRA_TITULO = "Segoe UI"

_CLARO = {"@FUNDO@": FUNDO, "@CARTAO@": BRANCO, "@TEXTO@": TINTA, "@SUAVE@": COR_SUAVE, "@BORDA@": BORDA,
          "@FILETE@": FILETE, "@VERDE@": VERDE, "@VERDE_ESCURO@": VERDE_ESCURO, "@VERDE_TINTA@": VERDE_TINTA,
          "@AZUL@": AZUL, "@AMBAR@": AMBAR, "@AMBAR_TINTA@": AMBAR_TINTA, "@LETRA@": LETRA,
          "@LETRA_TITULO@": LETRA_TITULO}


def carregar_letras() -> None:
    """Register the bundled faces (still used by the PDF); the screens use Segoe UI."""
    for ficheiro in sorted((_PASTA / "fontes").glob("*.ttf")):
        QFontDatabase.addApplicationFont(str(ficheiro))


def folha_de_estilo() -> str:
    texto = (_PASTA / "tema.qss").read_text(encoding="utf-8")
    # Longest markers first, so @VERDE@ never eats part of @VERDE_ESCURO@.
    for marca in sorted(_CLARO, key=len, reverse=True):
        texto = texto.replace(marca, _CLARO[marca])
    return texto


def aplicar_tema(app: QApplication) -> None:
    carregar_letras()
    app.setStyle("Fusion")
    app.setStyleSheet(folha_de_estilo())
    # Window and taskbar icon (the .exe icon itself is set in eucanutri.spec).
    app.setWindowIcon(QIcon(str(_PASTA / "icone.ico")))
