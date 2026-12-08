"""Visits screen: own visits (editable) and QField visits (read-only), with the report of the selected one."""
from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QPushButton, QStyle, QStyledItemDelegate, QVBoxLayout, QWidget)

from eucanutri_app.chave.motor import MotorChave
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.talhao import resumo_talhao
from eucanutri_app.relatorio.montar import Relatorio, montar_relatorio
from eucanutri_app.relatorio.pdf import exportar_pdf
from eucanutri_app.ui.icones import icone, pixmap
from eucanutri_app.ui.inicio import nome_propriedade
from eucanutri_app.ui.vista_relatorio import VistaRelatorio

ESTADOS = {"rascunho": "rascunho", "pendente": "pendente", "enviada": "enviada"}
CORES_ESTADO = {"rascunho": "#C77D24", "pendente": "#2778B8", "enviada": "#2E9E57", "QField": "#687771"}
# Badge per state, as in the design: (text, text colour, border colour)
BADGES = {"rascunho": ("Rascunho", "#9A5B12", "#E5B678"), "pendente": ("Por enviar", "#225F92", "#9DC0DA"),
          "enviada": ("Enviada", "#287B48", "#75B98C"), "QField": ("QField", "#5E6C66", "#D9E0DC")}
FILTROS = (("Todos os estados", None), ("Rascunhos", "rascunho"), ("Por enviar", "pendente"), ("Enviadas", "enviada"),
           ("QField", "QField"))
NOME, META, ESTADO = Qt.UserRole + 1, Qt.UserRole + 2, Qt.UserRole + 3


class DelegadoVisita(QStyledItemDelegate):
    """A visit row of the design: tinted icon square, name with its state badge, date and technician, chevron."""

    def sizeHint(self, _opcao, _indice):
        return QSize(300, 70)

    def paint(self, p: QPainter, opcao, indice):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        caixa = QRectF(opcao.rect)
        if opcao.state & QStyle.State_Selected:
            p.fillRect(caixa, QColor("#F0F8F3"))
            p.fillRect(QRectF(caixa.left(), caixa.top(), 3, caixa.height()), QColor("#2E9E57"))
        elif opcao.state & QStyle.State_MouseOver:
            p.fillRect(caixa, QColor("#F7FAF8"))
        p.setPen(QPen(QColor("#E8ECEA"), 1))
        p.drawLine(caixa.bottomLeft(), caixa.bottomRight())
        estado = indice.data(ESTADO) or "QField"
        cor = CORES_ESTADO.get(estado, "#687771")
        quadrado = QRectF(caixa.left() + 16, caixa.center().y() - 18, 36, 36)
        tinta = QColor(cor)
        tinta.setAlphaF(0.12)
        p.setPen(Qt.NoPen)
        p.setBrush(tinta)
        p.drawRoundedRect(quadrado, 8, 8)
        p.drawPixmap(int(quadrado.left() + 8), int(quadrado.top() + 8), pixmap("documento", cor, 20))
        x = quadrado.right() + 12
        letra = QFont(opcao.font)
        letra.setPointSizeF(9.5)
        letra.setBold(True)
        p.setFont(letra)
        p.setPen(QColor("#17231D"))
        nome = p.fontMetrics().elidedText(indice.data(NOME) or "", Qt.ElideRight, int(caixa.right() - x - 130))
        p.drawText(QRectF(x, caixa.top() + 13, caixa.right() - x, 20), Qt.AlignLeft | Qt.AlignVCenter, nome)
        largura_nome = p.fontMetrics().horizontalAdvance(nome)
        texto, cor_texto, cor_borda = BADGES.get(estado, BADGES["QField"])
        pequena = QFont(opcao.font)
        pequena.setPointSizeF(7.5)
        pequena.setBold(True)
        p.setFont(pequena)
        largura = p.fontMetrics().horizontalAdvance(texto) + 16
        badge = QRectF(x + largura_nome + 8, caixa.top() + 14, largura, 18)
        p.setPen(QPen(QColor(cor_borda), 1))
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(badge, 9, 9)
        p.setPen(QColor(cor_texto))
        p.drawText(badge, Qt.AlignCenter, texto)
        meta = QFont(opcao.font)
        meta.setPointSizeF(8.5)
        p.setFont(meta)
        p.setPen(QColor("#687771"))
        p.drawText(QRectF(x, caixa.top() + 37, caixa.right() - x - 30, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   indice.data(META) or "")
        p.drawPixmap(int(caixa.right() - 28), int(caixa.center().y() - 8), pixmap("chevron", "#9AA6A1", 16))
        p.restore()


def relatorio_da_visita(armazenamento: Armazenamento, visita: dict, motor: MotorChave) -> Relatorio:
    resumo = resumo_talhao(armazenamento, visita["id_parcela"])
    return montar_relatorio(visita, resumo, motor.avaliar(visita), visita.get("_imagem"), "em cache")


class EcraVisitas(QWidget):
    """Laid out as the Figma Make visits page: search, state filter and new visit on top; the visit list in a card on
    the left; on the right the selected visit's report as a white sheet on a grey preview pane."""
    titulo_pagina, antetitulo = "Visitas de campo", "Registos e relatórios"

    def __init__(self, armazenamento: Armazenamento, motor: MotorChave, ao_editar: Callable[[str], None],
                 ao_nova_visita: Callable[[], None] | None = None,
                 ao_abrir_relatorio: Callable[[str], None] | None = None):
        super().__init__()
        self._arm, self._motor, self._ao_editar = armazenamento, motor, ao_editar
        self._visitas: dict[str, dict] = {}
        self._relatorio: Relatorio | None = None

        # --- toolbar ---
        self.procura = QLineEdit()
        self.procura.setPlaceholderText("Pesquisar visita ou talhão")
        self.procura.addAction(icone("procurar", "#687771"), QLineEdit.LeadingPosition)
        self.procura.setClearButtonEnabled(True)
        self.procura.textChanged.connect(lambda _: self._filtrar())
        self.filtro = QComboBox()
        for texto, _valor in FILTROS:
            self.filtro.addItem(icone("filtro", "#687771"), texto)
        self.filtro.currentIndexChanged.connect(lambda _: self._filtrar())
        self.botao_nova = QPushButton("+  Nova visita")
        self.botao_nova.setProperty("class", "primario")
        self.botao_nova.setVisible(ao_nova_visita is not None)
        self.botao_nova.setToolTip("Escolha o talhão no mapa ou na lista e use «Nova visita» na página dele.")
        if ao_nova_visita is not None:
            self.botao_nova.clicked.connect(ao_nova_visita)
        barra = QHBoxLayout()
        barra.setSpacing(10)
        barra.addWidget(self.procura, 1)
        barra.addWidget(self.filtro)
        barra.addWidget(self.botao_nova)

        # --- list card ---
        self.lista = QListWidget(objectName="listaVisitas")
        self.lista.setItemDelegate(DelegadoVisita(self.lista))
        self.lista.setMouseTracking(True)
        self.lista.setStyleSheet("QListWidget#listaVisitas { border: none; border-top: 1px solid #E8ECEA;"
                                 " border-radius: 0; background: transparent; }")
        self.lista.currentItemChanged.connect(lambda item, _: self._mostrar(item))
        self.total = QLabel()
        self.total.setStyleSheet("font-weight: 700;")
        self.por_enviar = QLabel()
        self.por_enviar.setProperty("class", "pequeno")
        legenda = QHBoxLayout()
        legenda.setContentsMargins(16, 12, 16, 10)
        legenda.addWidget(self.total)
        legenda.addStretch(1)
        legenda.addWidget(self.por_enviar)
        cartao_lista = QFrame(objectName="secao")
        cartao_lista.setFixedWidth(380)
        coluna_lista = QVBoxLayout(cartao_lista)
        coluna_lista.setContentsMargins(0, 0, 0, 4)
        coluna_lista.setSpacing(0)
        coluna_lista.addLayout(legenda)
        coluna_lista.addWidget(self.lista, 1)

        # --- report preview ---
        self.vista = VistaRelatorio()
        self.vista.setStyleSheet("QTextBrowser { background: white; border: 1px solid #D5DBD7; border-radius: 3px; }")
        self.botao_editar = QPushButton("Editar visita")
        self.botao_pdf = QPushButton("Exportar PDF")
        self.botao_pdf.setIcon(icone("descarregar", "#FFFFFF"))
        self.botao_pdf.setProperty("class", "primario")
        self.botao_editar.clicked.connect(lambda: self._atual() and self._ao_editar(self._atual()))
        self.botao_pdf.clicked.connect(self._escolher_pdf)
        self.botao_abrir = QPushButton("Abrir relatório")
        self.botao_abrir.setVisible(ao_abrir_relatorio is not None)
        if ao_abrir_relatorio is not None:
            self.botao_abrir.clicked.connect(lambda: self._atual() and ao_abrir_relatorio(self._atual()))
        rotulo_previa = QLabel("Pré-visualização do relatório")
        rotulo_previa.setStyleSheet("font-weight: 700; color: #26352E;")
        topo_previa = QHBoxLayout()
        topo_previa.setContentsMargins(18, 12, 18, 12)
        topo_previa.addWidget(rotulo_previa, 1)
        papel = QFrame(objectName="fundoPapel")
        papel.setStyleSheet("QFrame#fundoPapel { background: #E8EBE8; border: none; border-top: 1px solid #DFE5E1;"
                            " border-bottom: 1px solid #DFE5E1; border-radius: 0; }")
        coluna_papel = QVBoxLayout(papel)
        coluna_papel.setContentsMargins(26, 20, 26, 20)
        coluna_papel.addWidget(self.vista)
        botoes = QHBoxLayout()
        botoes.setContentsMargins(18, 12, 18, 12)
        botoes.addStretch(1)
        botoes.addWidget(self.botao_editar)
        botoes.addWidget(self.botao_abrir)
        botoes.addWidget(self.botao_pdf)
        cartao_previa = QFrame(objectName="secao")
        coluna_previa = QVBoxLayout(cartao_previa)
        coluna_previa.setContentsMargins(0, 0, 0, 0)
        coluna_previa.setSpacing(0)
        coluna_previa.addLayout(topo_previa)
        coluna_previa.addWidget(papel, 1)
        coluna_previa.addLayout(botoes)

        corpo = QHBoxLayout()
        corpo.setSpacing(16)
        corpo.addWidget(cartao_lista)
        corpo.addWidget(cartao_previa, 1)
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 22, 28, 22)
        disposicao.setSpacing(14)
        disposicao.addLayout(barra)
        disposicao.addLayout(corpo, 1)
        self.atualizar()

    def atualizar(self) -> None:
        nomes = {p["id_parcela"]: " · ".join(str(x) for x in (nome_propriedade(p.get("dcr_ext_14")), p.get("cod_talhao")) if x)
                 for p in self._arm.linhas("parcelas_talhoes")}
        locais = self._arm.visitas()
        ids_locais = {v["id_visita_verif_carencia"] for v in locais}
        remotas = [v for v in self._arm.linhas("visitas_verif_carencia") if v["id_visita_verif_carencia"] not in ids_locais]
        self._visitas = {v["id_visita_verif_carencia"]: v for v in remotas + locais}
        self.lista.clear()
        for v in sorted(self._visitas.values(), key=lambda v: str(v.get("dt_visita") or ""), reverse=True):
            origem = ESTADOS.get(v.get("_estado"), "QField")
            data = str(v.get('dt_visita') or '')[:10]
            if len(data) == 10 and data[4] == "-":
                data = f"{data[8:10]}/{data[5:7]}/{data[:4]}"
            nome = str(nomes.get(v.get('id_parcela'), v.get('id_parcela')) or "Sem talhão")
            meta = f"{data} · {v.get('responsavel_registo') or '—'}"
            item = QListWidgetItem(f"{nome}\n{meta} · {origem}")
            item.setData(Qt.UserRole, v["id_visita_verif_carencia"])
            item.setData(NOME, nome)
            item.setData(META, meta)
            item.setData(ESTADO, origem)
            self.lista.addItem(item)
        n = len(self._visitas)
        self.total.setText("1 visita" if n == 1 else f"{n} visitas")
        pendentes = sum(1 for v in locais if v.get("_estado") in ("pendente", "rascunho"))
        self.por_enviar.setText(f"{pendentes} por sincronizar")
        self._filtrar()
        primeira = next((self.lista.item(i) for i in range(self.lista.count()) if not self.lista.item(i).isHidden()), None)
        if primeira is not None:
            self.lista.setCurrentItem(primeira)  # show a report straight away, as the design does
        else:
            self._mostrar(None)

    def _filtrar(self) -> None:
        termo = self.procura.text().strip().lower()
        estado = FILTROS[max(self.filtro.currentIndex(), 0)][1]
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            visivel = (not termo or termo in item.text().lower()) and (estado is None or item.data(ESTADO) == estado)
            item.setHidden(not visivel)

    def _atual(self) -> str | None:
        item = self.lista.currentItem()
        return item.data(Qt.UserRole) if item else None

    def _mostrar(self, item) -> None:
        visita = self._visitas.get(item.data(Qt.UserRole)) if item else None
        self._relatorio = relatorio_da_visita(self._arm, visita, self._motor) if visita else None
        self.vista.mostrar(self._relatorio)
        self.botao_pdf.setEnabled(self._relatorio is not None)
        self.botao_abrir.setEnabled(self._relatorio is not None)
        self.botao_editar.setEnabled(bool(visita and "_estado" in visita))

    def exportar_pdf(self, destino: Path) -> Path | None:
        return exportar_pdf(self._relatorio, destino) if self._relatorio else None

    def _escolher_pdf(self) -> None:
        caminho, _ = QFileDialog.getSaveFileName(self, "Guardar relatório", "relatorio_eucanutri.pdf", "PDF (*.pdf)")
        if caminho:
            self.exportar_pdf(Path(caminho))
