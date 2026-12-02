"""Visits screen: own visits (editable) and QField visits (read-only), with the report of the selected one."""
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog, QHBoxLayout, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QWidget

from eucanutri_app.chave.motor import MotorChave
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.talhao import resumo_talhao
from eucanutri_app.relatorio.montar import Relatorio, montar_relatorio
from eucanutri_app.relatorio.pdf import exportar_pdf
from eucanutri_app.ui.vista_relatorio import VistaRelatorio

ESTADOS = {"rascunho": "rascunho", "pendente": "pendente", "enviada": "enviada"}


def relatorio_da_visita(armazenamento: Armazenamento, visita: dict, motor: MotorChave) -> Relatorio:
    resumo = resumo_talhao(armazenamento, visita["id_parcela"])
    return montar_relatorio(visita, resumo, motor.avaliar(visita), visita.get("_imagem"), "em cache")


class EcraVisitas(QWidget):
    def __init__(self, armazenamento: Armazenamento, motor: MotorChave, ao_editar: Callable[[str], None]):
        super().__init__()
        self._arm, self._motor, self._ao_editar = armazenamento, motor, ao_editar
        self._visitas: dict[str, dict] = {}
        self._relatorio: Relatorio | None = None

        self.lista = QListWidget()
        self.lista.setFixedWidth(340)
        self.lista.currentItemChanged.connect(lambda item, _: self._mostrar(item))
        self.vista = VistaRelatorio()
        self.botao_editar = QPushButton("Editar visita")
        self.botao_pdf = QPushButton("Exportar PDF")
        self.botao_pdf.setProperty("class", "primario")
        self.botao_editar.clicked.connect(lambda: self._atual() and self._ao_editar(self._atual()))
        self.botao_pdf.clicked.connect(self._escolher_pdf)

        botoes = QHBoxLayout()
        botoes.addStretch(1)
        botoes.addWidget(self.botao_editar)
        botoes.addWidget(self.botao_pdf)
        direita = QVBoxLayout()
        direita.addWidget(self.vista, 1)
        direita.addLayout(botoes)
        corpo = QHBoxLayout(self)
        corpo.setContentsMargins(16, 16, 16, 16)
        corpo.addWidget(self.lista)
        corpo.addLayout(direita, 1)
        self.atualizar()

    def atualizar(self) -> None:
        nomes = {p["id_parcela"]: " ".join(str(x) for x in (p.get("dcr_ext_14"), p.get("cod_talhao")) if x)
                 for p in self._arm.linhas("parcelas_talhoes")}
        locais = self._arm.visitas()
        ids_locais = {v["id_visita_verif_carencia"] for v in locais}
        remotas = [v for v in self._arm.linhas("visitas_verif_carencia") if v["id_visita_verif_carencia"] not in ids_locais]
        self._visitas = {v["id_visita_verif_carencia"]: v for v in remotas + locais}
        self.lista.clear()
        for v in sorted(self._visitas.values(), key=lambda v: str(v.get("dt_visita") or ""), reverse=True):
            origem = ESTADOS.get(v.get("_estado"), "QField")
            texto = f"{str(v.get('dt_visita') or '')[:10]} · {nomes.get(v.get('id_parcela'), v.get('id_parcela'))}\n" \
                    f"{v.get('responsavel_registo') or '—'} · {origem}"
            item = QListWidgetItem(texto)
            item.setData(Qt.UserRole, v["id_visita_verif_carencia"])
            self.lista.addItem(item)
        self._mostrar(None)

    def _atual(self) -> str | None:
        item = self.lista.currentItem()
        return item.data(Qt.UserRole) if item else None

    def _mostrar(self, item) -> None:
        visita = self._visitas.get(item.data(Qt.UserRole)) if item else None
        self._relatorio = relatorio_da_visita(self._arm, visita, self._motor) if visita else None
        self.vista.mostrar(self._relatorio)
        self.botao_pdf.setEnabled(self._relatorio is not None)
        self.botao_editar.setEnabled(bool(visita and "_estado" in visita))

    def exportar_pdf(self, destino: Path) -> Path | None:
        return exportar_pdf(self._relatorio, destino) if self._relatorio else None

    def _escolher_pdf(self) -> None:
        caminho, _ = QFileDialog.getSaveFileName(self, "Guardar relatório", "relatorio_eucanutri.pdf", "PDF (*.pdf)")
        if caminho:
            self.exportar_pdf(Path(caminho))
