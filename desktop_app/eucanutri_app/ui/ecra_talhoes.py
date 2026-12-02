"""Stands screen: searchable list on the left, history cards and map on the right."""
from collections.abc import Callable
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QMessageBox, QPushButton, QScrollArea, QVBoxLayout, QWidget)

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.talhao import ResumoTalhao, procurar_talhoes, resumo_talhao, talhao_mais_proximo
from eucanutri_app.ui.cartoes import Cartao, chip_classe
from eucanutri_app.ui.mapa import geojson_talhao

REGIME = {2: "1.ª rotação", 3: "Talhadia"}


def rotulo_talhao(p: dict) -> str:
    return " · ".join(str(x) for x in (p.get("dcr_ext_14"), p.get("cod_talhao"), p.get("regiao")) if x)


def _linhas_medicoes(medicoes) -> str:
    if not medicoes or all(m.valor is None for m in medicoes):
        return '<span style="color:#6B7770">sem dados</span>'
    data = next((m.data for m in medicoes if m.data), None)
    linhas = [f"<b>{m.nutriente}</b> {'' if m.valor is None else f'{m.valor:g} {m.unidade}'} · {chip_classe(m.classe)}"
              for m in medicoes]
    return "<br>".join(linhas) + f'<br><span style="color:#6B7770">{data or "sem data"}</span>'


class EcraTalhoes(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_nova_visita: Callable[[str], None], com_mapa: bool = True,
                 online: Callable[[], bool] = lambda: True):
        super().__init__()
        self._arm = armazenamento
        self._ao_nova_visita = ao_nova_visita
        self._online = online
        self._atual: str | None = None

        self.procura = QLineEdit(placeholderText="Procurar propriedade, talhão ou região")
        self.procura.textChanged.connect(self._filtrar)
        self.lista = QListWidget()
        self.lista.currentItemChanged.connect(lambda item, _: item and self.selecionar(item.data(Qt.UserRole)))
        botao_proximo = QPushButton("📍 Mais próximo de mim")
        botao_proximo.clicked.connect(self._mais_proximo)
        esquerda = QVBoxLayout()
        esquerda.addWidget(self.procura)
        esquerda.addWidget(self.lista, 1)
        esquerda.addWidget(botao_proximo)

        self.titulo = QLabel("Escolha um talhão")
        self.titulo.setStyleSheet("font-size: 16pt; font-weight: 600;")
        self.subtitulo = QLabel()
        self.subtitulo.setProperty("class", "suave")
        self.botao_nova_visita = QPushButton("+ Nova visita")
        self.botao_nova_visita.setProperty("class", "primario")
        self.botao_nova_visita.setEnabled(False)
        self.botao_nova_visita.clicked.connect(lambda: self._atual and self._ao_nova_visita(self._atual))
        cabecalho = QHBoxLayout()
        textos = QVBoxLayout()
        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)
        cabecalho.addLayout(textos, 1)
        cabecalho.addWidget(self.botao_nova_visita, 0, Qt.AlignTop)

        self.cartao_folha = Cartao("Análise foliar")
        self.cartao_solo = Cartao("Análise de solo")
        self.cartao_contexto = Cartao("Contexto externo")
        self.cartao_diagnoses = Cartao("Diagnoses visuais (RAIZ)")
        self.cartao_fotos = Cartao("Fotografias")
        self.cartao_visitas = Cartao("Visitas de diagnóstico")
        grelha = QGridLayout()
        grelha.setSpacing(12)
        for i, cartao in enumerate([self.cartao_folha, self.cartao_solo, self.cartao_contexto,
                                    self.cartao_diagnoses, self.cartao_fotos, self.cartao_visitas]):
            grelha.addWidget(cartao, i // 3, i % 3)

        self.mapa = None
        direita = QVBoxLayout()
        direita.addLayout(cabecalho)
        direita.addLayout(grelha)
        if com_mapa:
            from eucanutri_app.ui.mapa import MapaTalhao

            self.mapa = MapaTalhao()
            self.mapa.setMinimumHeight(280)
            direita.addWidget(self.mapa, 1)
        else:
            direita.addStretch(1)
        conteudo = QWidget()
        conteudo.setLayout(direita)
        rolar = QScrollArea()
        rolar.setWidgetResizable(True)
        rolar.setWidget(conteudo)

        corpo = QHBoxLayout(self)
        corpo.setContentsMargins(16, 16, 16, 16)
        corpo.addLayout(esquerda, 0)
        corpo.addWidget(rolar, 1)
        self.lista.setFixedWidth(300)
        self.procura.setFixedWidth(300)
        self._filtrar("")

    def atualizar(self) -> None:
        self._filtrar(self.procura.text())
        if self._atual:
            self.selecionar(self._atual)

    def _filtrar(self, texto: str) -> None:
        self.lista.blockSignals(True)
        self.lista.clear()
        for p in sorted(procurar_talhoes(self._arm, texto), key=rotulo_talhao):
            item = QListWidgetItem(rotulo_talhao(p) or p["id_parcela"])
            item.setData(Qt.UserRole, p["id_parcela"])
            self.lista.addItem(item)
        self.lista.blockSignals(False)
        if not self.lista.count():
            self.titulo.setText("Sem talhões" if texto else "Sem dados: sincronize para descarregar os talhões")

    def _mais_proximo(self) -> None:
        try:
            from PySide6.QtPositioning import QGeoPositionInfoSource
            fonte = QGeoPositionInfoSource.createDefaultSource(self)
        except ImportError:
            fonte = None
        if fonte is None:
            QMessageBox.information(self, "Localização", "A localização do computador não está disponível.")
            return
        self._fonte = fonte

        def recebida(posicao):
            c = posicao.coordinate()
            parcela = talhao_mais_proximo(self._arm, c.latitude(), c.longitude())
            if parcela:
                self.selecionar(parcela["id_parcela"])

        fonte.positionUpdated.connect(recebida)
        fonte.errorOccurred.connect(lambda _: QMessageBox.information(self, "Localização", "Não foi possível obter a localização."))
        fonte.requestUpdate(15000)

    def selecionar(self, id_parcela: str) -> None:
        self._atual = id_parcela
        resumo = resumo_talhao(self._arm, id_parcela)
        p = resumo.parcela
        self.titulo.setText(rotulo_talhao(p) or id_parcela)
        detalhes = [REGIME.get(p.get("cd_regime"), ""), f"{p['area_ha']:.1f} ha" if p.get("area_ha") else "",
                    f"clone {p['clone']}" if p.get("clone") else "", f"{p['idade']:g} anos" if p.get("idade") else ""]
        self.subtitulo.setText(" · ".join(d for d in detalhes if d))
        self.botao_nova_visita.setEnabled(True)
        self._preencher(resumo)
        if self.mapa is not None:
            self.mapa.mostrar(geojson_talhao(p, resumo.fotos), self._online())

    def _preencher(self, r: ResumoTalhao) -> None:
        folha = _linhas_medicoes(r.folha)
        if r.carencias_folha:
            folha += f'<br><b style="color:#C0392B">Em carência: {", ".join(r.carencias_folha)}</b>'
        self.cartao_folha.definir_html(folha)
        self.cartao_solo.definir_html(_linhas_medicoes(r.solo))
        if r.contexto:
            self.cartao_contexto.definir_html("<br>".join(
                f"<b>{escape(str(c.get('codigo')))}</b> {escape(str(c.get('condicao')))}: "
                f"{escape(str(c.get('estado')).replace('_', ' '))}" for c in r.contexto))
        else:
            self.cartao_contexto.definir_html('<span style="color:#6B7770">dados insuficientes</span>')
        if r.diagnoses:
            linhas = [f"{d.get('ano') or '—'}: nutricional {d.get('desordem_nutricional') or '—'}"
                      f"{' · ' + escape(str(d['tipo_desordem'])) if d.get('tipo_desordem') else ''}" for d in r.diagnoses[-5:]]
            self.cartao_diagnoses.definir_html("<br>".join(linhas))
        else:
            self.cartao_diagnoses.definir_html('<span style="color:#6B7770">sem dados</span>')
        n = len(r.fotos)
        self.cartao_fotos.definir_html(f"{n} fotografia(s) histórica(s)<br><span style='color:#6B7770'>foto não disponível offline</span>"
                                       if n else '<span style="color:#6B7770">sem dados</span>')
        if r.visitas:
            linhas = [f"{str(v.get('dt_visita') or '')[:10]} · {escape(str(v.get('responsavel_registo') or '—'))} · "
                      f"{v.get('_estado', 'QField')}" for v in r.visitas[-5:]]
            self.cartao_visitas.definir_html("<br>".join(linhas))
        else:
            self.cartao_visitas.definir_html('<span style="color:#6B7770">sem visitas</span>')
