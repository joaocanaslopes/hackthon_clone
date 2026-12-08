"""All stands, as the Figma Make "Todos os talhões" page: a search field over a table of stands (name and code, region,
area, clone, state); choosing one opens its page. Starred stands show a ★."""
from collections.abc import Callable

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QStyle,
                               QStyledItemDelegate, QVBoxLayout, QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import favoritos
from eucanutri_app.dominio.talhao import folha_por_talhao, procurar_talhoes
from eucanutri_app.ui.ecra_talhao import rotulo_talhao
from eucanutri_app.ui.icones import icone, pixmap
from eucanutri_app.ui.inicio import nome_propriedade

NOME, CODIGO, REGIAO, AREA, CLONE, ESTADO, MARCADO = (Qt.UserRole + i for i in range(1, 8))
# Column starts as fractions of the row width: Talhão | Região | Área | Clone | Estado
COLUNAS = (0.0, 0.34, 0.50, 0.62, 0.74)
BADGES = {"carencia": ("#A85C23", "#D9894F"), "bem": ("#287B48", "#75B98C"), "sem": ("#5E6C66", "#D9E0DC")}


class DelegadoTalhao(QStyledItemDelegate):
    """One table row of the design, painted: bold name over the code, the facts in columns, the state as a badge."""

    def sizeHint(self, _opcao, _indice):
        return QSize(600, 58)

    def paint(self, p: QPainter, opcao, indice):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        caixa = QRectF(opcao.rect)
        if opcao.state & QStyle.State_Selected:
            p.fillRect(caixa, QColor("#F0F8F3"))
        elif opcao.state & QStyle.State_MouseOver:
            p.fillRect(caixa, QColor("#F7FAF8"))
        p.setPen(QPen(QColor("#E8ECEA"), 1))
        p.drawLine(caixa.bottomLeft(), caixa.bottomRight())
        util = caixa.adjusted(20, 0, -44, 0)
        x = [util.left() + f * util.width() for f in COLUNAS]
        letra = QFont(opcao.font)
        letra.setPointSizeF(9.5)
        letra.setBold(True)
        p.setFont(letra)
        p.setPen(QColor("#17231D"))
        nome = ("★ " if indice.data(MARCADO) else "") + (indice.data(NOME) or "")
        p.drawText(QRectF(x[0], caixa.top() + 9, x[1] - x[0] - 12, 20), Qt.AlignLeft | Qt.AlignVCenter,
                   p.fontMetrics().elidedText(nome, Qt.ElideRight, int(x[1] - x[0] - 12)))
        normal = QFont(opcao.font)
        normal.setPointSizeF(8.5)
        p.setFont(normal)
        p.setPen(QColor("#687771"))
        p.drawText(QRectF(x[0], caixa.top() + 30, x[1] - x[0], 18), Qt.AlignLeft | Qt.AlignVCenter,
                   indice.data(CODIGO) or "")
        normal.setPointSizeF(9)
        p.setFont(normal)
        p.setPen(QColor("#26352E"))
        for i, papel in ((1, REGIAO), (2, AREA), (3, CLONE)):
            p.drawText(QRectF(x[i], caixa.top(), x[i + 1] - x[i] - 8, caixa.height()), Qt.AlignLeft | Qt.AlignVCenter,
                       indice.data(papel) or "—")
        tom, texto = indice.data(ESTADO) or ("sem", "Sem análise")
        cor_texto, cor_borda = BADGES[tom]
        pequena = QFont(opcao.font)
        pequena.setPointSizeF(7.5)
        pequena.setBold(True)
        p.setFont(pequena)
        largura = p.fontMetrics().horizontalAdvance(texto) + 18
        badge = QRectF(x[4], caixa.center().y() - 10, largura, 20)
        p.setPen(QPen(QColor(cor_borda), 1))
        p.setBrush(QColor("#FFFFFF"))
        p.drawRoundedRect(badge, 10, 10)
        p.setPen(QColor(cor_texto))
        p.drawText(badge, Qt.AlignCenter, texto)
        p.drawPixmap(int(caixa.right() - 32), int(caixa.center().y() - 8), pixmap("chevron", "#9AA6A1", 16))
        p.restore()


class EcraListaTalhoes(QWidget):
    barra_mudou = Signal()
    titulo_pagina, antetitulo = "Todos os talhões", ""

    def __init__(self, armazenamento: Armazenamento, ao_abrir: Callable[[str], None]):
        super().__init__()
        self._arm = armazenamento
        self.procura = QLineEdit(placeholderText="Pesquisar por nome, código ou região")
        self.procura.addAction(icone("procurar", "#687771"), QLineEdit.LeadingPosition)
        self.procura.setClearButtonEnabled(True)
        self.procura.textChanged.connect(self._filtrar)
        self.mensagem = QLabel()
        self.mensagem.setProperty("class", "suave")

        cabeca = QWidget(objectName="transparente")
        linha_cabeca = QHBoxLayout(cabeca)
        linha_cabeca.setContentsMargins(20, 10, 44, 10)
        linha_cabeca.setSpacing(0)
        for i, nome in enumerate(("Talhão", "Região", "Área", "Clone", "Estado")):
            rotulo = QLabel(nome.upper())
            rotulo.setProperty("class", "eyebrow")
            fim = COLUNAS[i + 1] if i + 1 < len(COLUNAS) else 1.0
            linha_cabeca.addWidget(rotulo, round(100 * (fim - COLUNAS[i])))
        self.lista = QListWidget(objectName="tabelaTalhoes")
        self.lista.setItemDelegate(DelegadoTalhao(self.lista))
        self.lista.setMouseTracking(True)
        self.lista.setStyleSheet("QListWidget#tabelaTalhoes { border: none; border-top: 1px solid #E8ECEA;"
                                 " border-radius: 0; background: transparent; }")
        self.lista.itemActivated.connect(lambda item: ao_abrir(item.data(Qt.UserRole)))
        self.lista.itemClicked.connect(lambda item: ao_abrir(item.data(Qt.UserRole)))
        tabela = QFrame(objectName="secao")
        coluna = QVBoxLayout(tabela)
        coluna.setContentsMargins(0, 4, 0, 4)
        coluna.setSpacing(0)
        coluna.addWidget(cabeca)
        coluna.addWidget(self.lista, 1)

        barra = QHBoxLayout()
        barra.setSpacing(12)
        barra.addWidget(self.procura, 1)
        barra.addWidget(self.mensagem)
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 22, 28, 22)
        disposicao.setSpacing(14)
        disposicao.addLayout(barra)
        disposicao.addWidget(tabela, 1)
        self._filtrar("")

    def atualizar(self) -> None:
        self._filtrar(self.procura.text())

    def _filtrar(self, texto: str) -> None:
        marcados = favoritos(self._arm)
        folhas = folha_por_talhao(self._arm)
        self.lista.clear()
        for p in sorted(procurar_talhoes(self._arm, texto), key=rotulo_talhao):
            marcado = p["id_parcela"] in marcados
            item = QListWidgetItem(("★ " if marcado else "") + (rotulo_talhao(p) or p["id_parcela"]))
            item.setData(Qt.UserRole, p["id_parcela"])
            item.setData(NOME, nome_propriedade(p.get("dcr_ext_14")) or str(p.get("cod_talhao") or p["id_parcela"]))
            item.setData(CODIGO, str(p.get("cod_talhao") or ""))
            item.setData(REGIAO, str(p.get("regiao") or ""))
            area = p.get("area_ha")
            item.setData(AREA, f"{area:.1f} ha".replace(".", ",") if isinstance(area, (int, float)) else "")
            item.setData(CLONE, str(p.get("clone") or ""))
            item.setData(MARCADO, marcado)
            folha, carencias = folhas.get(p["id_parcela"], ([], []))
            if carencias:
                estado = ("carencia", "Carência: " + " + ".join(carencias))
            elif any(m.valor is not None for m in folha):
                estado = ("bem", "Sem carências")
            else:
                estado = ("sem", "Sem análise")
            item.setData(ESTADO, estado)
            self.lista.addItem(item)
        n = self.lista.count()
        total = len(self._arm.linhas("parcelas_talhoes"))
        if n:
            self.mensagem.setText(f"{n} de {total} talhões" if texto else f"{n} talhões")
        elif texto:
            self.mensagem.setText("Nenhum talhão encontrado.")
        else:
            self.mensagem.setText("Sem dados: sincronize para descarregar os talhões.")
        self.antetitulo = f"{total} registos" if total else ""
        self.barra_mudou.emit()
