"""Sync screen: last refresh, pending visits, errors, and a "sync now" button (runs in a worker thread)."""
from collections.abc import Callable
from html import escape

from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.enviar import ResultadoEnvio
from eucanutri_app.ui.cartoes import cabeca_cartao, cartao_kpi, etiqueta, linha_contexto
from eucanutri_app.ui.icones import icone, pixmap
from eucanutri_app.ui.inicio import nome_propriedade
from eucanutri_app.ui.tema import AMBAR, AZUL, VERDE


class _Sinais(QObject):
    terminou = Signal(object)
    falhou = Signal(str)


class _Tarefa(QRunnable):
    def __init__(self, funcao):
        super().__init__()
        self.sinais = _Sinais()
        self._funcao = funcao

    def run(self):
        try:
            self.sinais.terminou.emit(self._funcao())
        except Exception as erro:
            self.sinais.falhou.emit(str(erro) or type(erro).__name__)


class EcraSincronizacao(QWidget):
    """Laid out as the Figma Make sync page: a status hero with the action, three KPI cards, the local send queue and
    a note on how offline work behaves."""
    sincronizado = Signal()
    titulo_pagina, antetitulo = "Sincronização", "Dados e trabalho offline"

    def __init__(self, armazenamento: Armazenamento, sincronizar: Callable[[], ResultadoEnvio],
                 ao_sessao_expirada: Callable[[], None]):
        super().__init__()
        self._arm, self._sincronizar, self._ao_sessao_expirada = armazenamento, sincronizar, ao_sessao_expirada
        self._tarefa = None

        # --- status hero ---
        heroi = QFrame(objectName="heroiSync")
        heroi.setStyleSheet("QFrame#heroiSync { border: 1px solid #DFE5E1; border-radius: 7px;"
                            " background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #FFFFFF, stop:1 #EEF8F1); }")
        pulso = QLabel()
        pulso.setFixedSize(54, 54)
        pulso.setAlignment(Qt.AlignCenter)
        pulso.setPixmap(pixmap("wifi", VERDE, 24))
        pulso.setStyleSheet("background: #E1F2E7; border: 6px solid #F1F8F3; border-radius: 27px;")
        estado = QLabel("ESTADO ATUAL")
        estado.setProperty("class", "eyebrow")
        self.titulo_estado = QLabel("Pronto para sincronizar")
        self.titulo_estado.setStyleSheet("font-size: 15pt; font-weight: 700; color: #17231D;")
        nota = QLabel("Os dados locais estão seguros neste dispositivo.")
        nota.setProperty("class", "suave")
        self.rotulo_resultado = QLabel()
        self.rotulo_resultado.setWordWrap(True)
        self.rotulo_resultado.setTextFormat(Qt.RichText)
        textos = QVBoxLayout()
        textos.setSpacing(3)
        textos.addWidget(estado)
        textos.addWidget(self.titulo_estado)
        textos.addWidget(nota)
        textos.addWidget(self.rotulo_resultado)
        self.botao = QPushButton("Sincronizar agora")
        self.botao.setProperty("class", "primario")
        self.botao.setIcon(icone("sincronizar", "#FFFFFF"))
        self.botao.clicked.connect(self.iniciar)
        linha = QHBoxLayout(heroi)
        linha.setContentsMargins(22, 20, 22, 20)
        linha.setSpacing(16)
        linha.addWidget(pulso, 0, Qt.AlignVCenter)
        linha.addLayout(textos, 1)
        linha.addWidget(self.botao, 0, Qt.AlignVCenter)

        # --- KPIs ---
        kpi_dados, self.valor_atualizacao, self.nota_atualizacao = cartao_kpi("Última atualização", "sincronizar", VERDE)
        kpi_visitas, self.valor_pendentes, self.rotulo_pendentes = cartao_kpi("Visitas por enviar", "sem_rede", AMBAR)
        kpi_fotos, self.valor_fotos, self.nota_fotos = cartao_kpi("Fotografias pendentes", "camara", "#A34D32")
        self.rotulo_atualizacao = self.nota_atualizacao
        kpis = QHBoxLayout()
        kpis.setSpacing(14)
        for kpi in (kpi_dados, kpi_visitas, kpi_fotos):
            kpis.addWidget(kpi, 1)

        # --- send queue ---
        fila = QFrame(objectName="secao")
        self.etiqueta_fila = etiqueta("0 pendentes", "aviso")
        self._linhas_fila = QVBoxLayout()
        self._linhas_fila.setSpacing(0)
        coluna = QVBoxLayout(fila)
        coluna.setContentsMargins(20, 16, 20, 12)
        coluna.setSpacing(10)
        coluna.addLayout(cabeca_cartao("Fila de envio", "Alterações neste dispositivo", self.etiqueta_fila))
        coluna.addLayout(self._linhas_fila)

        # --- offline note ---
        info = QFrame(objectName="infoOffline")
        info.setStyleSheet("QFrame#infoOffline { background: #EEF4F8; border: 1px solid #D3E3EF; border-radius: 7px; }")
        icone_info = QLabel()
        icone_info.setPixmap(pixmap("sem_rede", AZUL, 22))
        titulo_info = QLabel("Como funciona o modo offline?")
        titulo_info.setStyleSheet("font-weight: 700;")
        texto_info = QLabel("Pode consultar talhões, registar visitas e analisar fotografias sem ligação. As alterações "
                            "ficam guardadas neste computador e são enviadas na próxima sincronização.")
        texto_info.setWordWrap(True)
        texto_info.setProperty("class", "suave")
        textos_info = QVBoxLayout()
        textos_info.setSpacing(2)
        textos_info.addWidget(titulo_info)
        textos_info.addWidget(texto_info)
        linha_info = QHBoxLayout(info)
        linha_info.setContentsMargins(18, 14, 18, 14)
        linha_info.setSpacing(14)
        linha_info.addWidget(icone_info, 0, Qt.AlignTop)
        linha_info.addLayout(textos_info, 1)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 24, 28, 24)
        disposicao.setSpacing(16)
        disposicao.addWidget(heroi)
        disposicao.addLayout(kpis)
        disposicao.addWidget(fila)
        disposicao.addWidget(info)
        disposicao.addStretch(1)
        self.atualizar()

    def atualizar(self) -> None:
        ultima = self._arm.meta("ultima_atualizacao")
        if ultima:
            dia, _, hora = ultima[:16].partition("T")
            ano, mes, d = (dia.split("-") + ["", "", ""])[:3]
            self.valor_atualizacao.setText(f"{d}/{mes}/{ano}")
            self.nota_atualizacao.setText(f"às {hora}" if hora else "")
        else:
            self.valor_atualizacao.setText("—")
            self.nota_atualizacao.setText("nunca atualizado")
        pendentes = self._arm.visitas("pendente")
        rascunhos = self._arm.visitas("rascunho")
        n = len(pendentes)
        self.valor_pendentes.setText(str(n))
        self.rotulo_pendentes.setText("Nenhuma visita por enviar" if n == 0 else
                                      "1 visita por enviar" if n == 1 else f"{n} visitas por enviar")
        fotos = sum(1 for v in pendentes + rascunhos for f in self._arm.fotos_da_visita(v["id_visita_verif_carencia"])
                    if f.get("_estado") != "enviada")
        self.valor_fotos.setText(str(fotos))
        self.nota_fotos.setText("prontas para envio" if fotos else "nenhuma")
        self._preencher_fila(pendentes, rascunhos)

    def _preencher_fila(self, pendentes: list[dict], rascunhos: list[dict]) -> None:
        while self._linhas_fila.count():
            item = self._linhas_fila.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.hide()
                widget.deleteLater()
        total = len(pendentes) + len(rascunhos)
        self.etiqueta_fila.setText(f"{total} pendente" if total == 1 else f"{total} pendentes")
        self.etiqueta_fila.setVisible(bool(total))
        if not total:
            vazio = QLabel("Nada por enviar: todas as visitas deste computador já estão no servidor.")
            vazio.setProperty("class", "suave")
            self._linhas_fila.addWidget(vazio)
            return
        nomes = {p.get("id_parcela"): nome_propriedade(p.get("dcr_ext_14")) for p in self._arm.linhas("parcelas_talhoes")}
        codigos = {p.get("id_parcela"): p.get("cod_talhao") for p in self._arm.linhas("parcelas_talhoes")}
        for v, pronto in [(v, True) for v in pendentes] + [(v, False) for v in rascunhos]:
            id_parcela = v.get("id_parcela")
            nome = " · ".join(str(x) for x in (nomes.get(id_parcela), codigos.get(id_parcela)) if x) or str(id_parcela or "Sem talhão")
            n_fotos = len(self._arm.fotos_da_visita(v["id_visita_verif_carencia"]))
            data = str(v.get("dt_visita") or "")[:10]
            if len(data) == 10 and data[4] == "-":
                data = f"{data[8:10]}/{data[5:7]}/{data[:4]}"
            detalhe = " · ".join(x for x in (data, "Visita completa" if pronto else "Rascunho",
                                             f"{n_fotos} fotografia" + ("" if n_fotos == 1 else "s")) if x)
            self._linhas_fila.addWidget(linha_contexto("documento", "#EEF4F8" if pronto else "#FFF1DD",
                                                       AZUL if pronto else AMBAR, nome, detalhe,
                                                       etiqueta("Pronto", "bem") if pronto else etiqueta("Rascunho", "rascunho")))

    def iniciar(self) -> None:
        self.botao.setEnabled(False)
        self.botao.setText("A sincronizar…")
        self.titulo_estado.setText("A sincronizar dados…")
        self.rotulo_resultado.setText("A sincronizar…")
        self._tarefa = _Tarefa(self._sincronizar)
        self._tarefa.sinais.terminou.connect(self._terminou)
        self._tarefa.sinais.falhou.connect(self._falhou)
        QThreadPool.globalInstance().start(self._tarefa)

    def _repor(self) -> None:
        self.botao.setEnabled(True)
        self.botao.setText("Sincronizar agora")
        self.titulo_estado.setText("Pronto para sincronizar")

    def _terminou(self, resultado: ResultadoEnvio) -> None:
        self._repor()
        self.atualizar()
        if resultado.sessao_expirada:
            self.rotulo_resultado.setText("A sessão expirou: entre de novo. As visitas continuam guardadas.")
            self._ao_sessao_expirada()
            return
        n = resultado.enviadas
        texto = "Nenhuma visita enviada." if n == 0 else "1 visita enviada." if n == 1 else f"{n} visitas enviadas."
        if resultado.falhadas:
            texto += "<br><b>Não enviadas:</b><br>" + "<br>".join(f"{escape(i)}: {escape(m)}" for i, m in resultado.falhadas)
        self.rotulo_resultado.setText(texto)
        self.sincronizado.emit()

    def _falhou(self, mensagem: str) -> None:
        self._repor()
        self.rotulo_resultado.setText(f"Não foi possível sincronizar: {escape(mensagem)}")
