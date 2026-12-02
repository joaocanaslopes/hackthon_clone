"""Entry point: python -m eucanutri_app"""
import sys

from PySide6.QtWidgets import QApplication

from eucanutri_app.ui.janela_principal import JanelaPrincipal
from eucanutri_app.ui.tema import aplicar_tema


def main() -> int:
    app = QApplication(sys.argv)
    aplicar_tema(app)
    janela = JanelaPrincipal()
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
