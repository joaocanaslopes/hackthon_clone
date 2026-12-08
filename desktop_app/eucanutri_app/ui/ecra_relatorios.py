"""Reports, as the Figma Make report page: the full evaluation report of one visit as a white sheet on the grey
desk, with the visit picker, "Imprimir" and "Exportar PDF" above it."""
from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from eucanutri_app.chave.motor import MotorChave
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.relatorio.montar import Relatorio
from eucanutri_app.relatorio.pdf import exportar_pdf
from eucanutri_app.ui.ecra_visitas import relatorio_da_visita
from eucanutri_app.ui.icones import icone
from eucanutri_app.ui.inicio import nome_propriedade
from eucanutri_app.ui.vista_relatorio import VistaRelatorio


class EcraRelatorios(QWidget):
    barra_mudou = Signal()
    titulo_pagina, antetitulo = "Relatório de avaliação", ""

    def __init__(self, armazenamento: Armazenamento, motor: MotorChave):
        super().__init__()
        self._arm, self._motor = armazenamento, motor
        self._relatorio: Relatorio | None = None
        self._visitas: dict[str, dict] = {}

        rotulo = QLabel("Visita")
        rotulo.setStyleSheet("font-weight: 700;")
        self.visita = QComboBox()
        self.visita.setMinimumWidth(380)
        self.visita.currentIndexChanged.connect(lambda _: self._mostrar())
        self.botao_imprimir = QPushButton("Imprimir")
        self.botao_imprimir.clicked.connect(self._imprimir)
        self.botao_pdf = QPushButton("Exportar PDF")
        self.botao_pdf.setProperty("class", "primario")
        self.botao_pdf.setIcon(icone("descarregar", "#FFFFFF"))
        self.botao_pdf.clicked.connect(self._escolher_pdf)
        barra = QHBoxLayout()
        barra.setSpacing(10)
        barra.addWidget(rotulo)
        barra.addWidget(self.visita)
        barra.addStretch(1)
        barra.addWidget(self.botao_imprimir)
        barra.addWidget(self.botao_pdf)

        self.vista = VistaRelatorio()
        self.vista.setMaximumWidth(980)
        self.vista.setStyleSheet("QTextBrowser { background: white; border: 1px solid #D5DBD7; border-radius: 3px;"
                                 " padding: 30px 40px; }")
        mesa = QFrame(objectName="mesaRelatorio")
        mesa.setStyleSheet("QFrame#mesaRelatorio { background: #E8EBE8; border: 1px solid #DFE5E1; border-radius: 7px; }")
        linha_mesa = QHBoxLayout(mesa)
        linha_mesa.setContentsMargins(24, 22, 24, 22)
        linha_mesa.addStretch(1)
        linha_mesa.addWidget(self.vista, 40)
        linha_mesa.addStretch(1)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 22, 28, 22)
        disposicao.setSpacing(14)
        disposicao.addLayout(barra)
        disposicao.addWidget(mesa, 1)
        self.atualizar()

    def atualizar(self) -> None:
        """Refill the visit picker (newest first), keeping the chosen visit when it still exists."""
        atual = self.visita.currentData()
        nomes = {p["id_parcela"]: " · ".join(str(x) for x in (nome_propriedade(p.get("dcr_ext_14")), p.get("cod_talhao")) if x)
                 for p in self._arm.linhas("parcelas_talhoes")}
        locais = self._arm.visitas()
        ids_locais = {v["id_visita_verif_carencia"] for v in locais}
        remotas = [v for v in self._arm.linhas("visitas_verif_carencia") if v["id_visita_verif_carencia"] not in ids_locais]
        self._visitas = {v["id_visita_verif_carencia"]: v for v in remotas + locais}
        self.visita.blockSignals(True)
        self.visita.clear()
        for v in sorted(self._visitas.values(), key=lambda v: str(v.get("dt_visita") or ""), reverse=True):
            data = str(v.get("dt_visita") or "")[:10]
            if len(data) == 10 and data[4] == "-":
                data = f"{data[8:10]}/{data[5:7]}/{data[:4]}"
            self.visita.addItem(f"{nomes.get(v.get('id_parcela'), v.get('id_parcela'))} · {data}",
                                v["id_visita_verif_carencia"])
        indice = self.visita.findData(atual)
        self.visita.setCurrentIndex(indice if indice >= 0 else 0)
        self.visita.blockSignals(False)
        self._mostrar()

    def abrir(self, id_visita: str) -> None:
        self.atualizar()
        indice = self.visita.findData(id_visita)
        if indice >= 0:
            self.visita.setCurrentIndex(indice)

    def _mostrar(self) -> None:
        visita = self._visitas.get(self.visita.currentData())
        self._relatorio = relatorio_da_visita(self._arm, visita, self._motor) if visita else None
        if self._relatorio is None:
            self.vista.setHtml("<p style='color:#687771'>Ainda não há visitas. Os relatórios aparecem aqui depois de "
                               "registar ou sincronizar uma visita.</p>")
        else:
            self.vista.mostrar(self._relatorio)
        self.botao_pdf.setEnabled(self._relatorio is not None)
        self.botao_imprimir.setEnabled(self._relatorio is not None)
        self.antetitulo = self.visita.currentText()
        self.barra_mudou.emit()

    def exportar_pdf(self, destino: Path) -> Path | None:
        return exportar_pdf(self._relatorio, destino) if self._relatorio else None

    def _escolher_pdf(self) -> None:
        caminho, _ = QFileDialog.getSaveFileName(self, "Guardar relatório", "relatorio_eucanutri.pdf", "PDF (*.pdf)")
        if caminho:
            self.exportar_pdf(Path(caminho))

    def _imprimir(self) -> None:
        from PySide6.QtPrintSupport import QPrintDialog, QPrinter

        impressora = QPrinter(QPrinter.HighResolution)
        if QPrintDialog(impressora, self).exec():
            self.vista.document().print_(impressora)
