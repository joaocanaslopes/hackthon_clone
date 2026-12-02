"""New-visit wizard: identification, context, symptoms, photos + classification, result."""
from html import escape
from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal
from PySide6.QtWidgets import (QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QScrollArea, QStackedWidget,
                               QVBoxLayout, QWidget)

from eucanutri_app.chave.campos import SECOES, Campo
from eucanutri_app.chave.motor import MotorChave
from eucanutri_app.classificador.modelo import CLASSES, FormatoNaoSuportado
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.fotos import importar_foto
from eucanutri_app.relatorio.montar import TEXTO_CHAVE_PENDENTE

PASSOS = ["Identificação", "Contexto e despiste", "Sintomas", "Fotos e classificação", "Resultado"]
TEXTO_LONGO = {"observacoes", "conclusao_tecnica", "descricao_factores", "contexto_obervacoes"}


class _Sinais(QObject):
    pronto = Signal(str, dict, str)
    falhou = Signal(str, str)


class _Classificar(QRunnable):
    def __init__(self, classificador, id_foto: str, id_visita: str, caminho: Path):
        super().__init__()
        self.sinais = _Sinais()
        self._classificador, self._id, self._visita, self._caminho = classificador, id_foto, id_visita, caminho

    def run(self):
        try:
            self.sinais.pronto.emit(self._id, self._classificador.classificar(self._caminho), self._visita)
        except FormatoNaoSuportado:
            self.sinais.falhou.emit(self._id, "Formato de imagem não suportado.")
        except Exception as erro:
            self.sinais.falhou.emit(self._id, str(erro))


def _widget(campo: Campo) -> QWidget:
    if campo.tipo in ("sim_nao", "escolha"):
        caixa = QComboBox()
        caixa.addItems([""] + (campo.opcoes or []))
        return caixa
    if campo.coluna in TEXTO_LONGO:
        texto = QPlainTextEdit()
        texto.setFixedHeight(70)
        return texto
    linha = QLineEdit()
    if campo.tipo == "data":
        linha.setPlaceholderText("AAAA-MM-DD")
    return linha


def _ler(widget: QWidget) -> str | None:
    if isinstance(widget, QComboBox):
        valor = widget.currentText()
    elif isinstance(widget, QPlainTextEdit):
        valor = widget.toPlainText()
    else:
        valor = widget.text()
    return valor.strip() or None


def _escrever(widget: QWidget, valor) -> None:
    texto = "" if valor is None else str(valor)
    if isinstance(widget, QComboBox):
        widget.setCurrentText(texto)
    elif isinstance(widget, QPlainTextEdit):
        widget.setPlainText(texto)
    else:
        widget.setText(texto)


class EcraVisita(QWidget):
    concluida = Signal(str)

    def __init__(self, armazenamento: Armazenamento, classificador, motor: MotorChave, pasta_fotos: Path | None = None):
        super().__init__()
        self._arm, self._classificador, self._motor = armazenamento, classificador, motor
        self._pasta_fotos = pasta_fotos
        self._visita: dict | None = None
        self._tarefas = []
        self.campos: dict[str, QWidget] = {}

        self.titulo = QLabel("Nova visita")
        self.titulo.setStyleSheet("font-size: 16pt; font-weight: 600;")
        self.passo_rotulo = QLabel()
        self.passo_rotulo.setProperty("class", "suave")
        self.passos = QStackedWidget()
        self.passos.addWidget(self._pagina_identificacao())
        for secao in SECOES[:2]:
            self.passos.addWidget(self._pagina_formulario(secao.campos, ajuda=secao.titulo == "Sintomas"))
        self.passos.addWidget(self._pagina_fotos())
        self.passos.addWidget(self._pagina_resultado())

        self.botao_anterior = QPushButton("← Anterior")
        self.botao_seguinte = QPushButton("Seguinte →")
        self.botao_rascunho = QPushButton("Guardar rascunho")
        self.botao_concluir = QPushButton("Concluir visita")
        self.botao_concluir.setProperty("class", "primario")
        self.botao_anterior.clicked.connect(lambda: self._ir(self.passos.currentIndex() - 1))
        self.botao_seguinte.clicked.connect(lambda: self._ir(self.passos.currentIndex() + 1))
        self.botao_rascunho.clicked.connect(self.guardar)
        self.botao_concluir.clicked.connect(self._concluir)
        barra = QHBoxLayout()
        barra.addWidget(self.botao_anterior)
        barra.addWidget(self.botao_seguinte)
        barra.addStretch(1)
        barra.addWidget(self.botao_rascunho)
        barra.addWidget(self.botao_concluir)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        disposicao.addWidget(self.titulo)
        disposicao.addWidget(self.passo_rotulo)
        disposicao.addWidget(self.passos, 1)
        disposicao.addLayout(barra)
        self._ir(0, guardar=False)

    # Pages ---------------------------------------------------------------------------------------
    def _pagina_identificacao(self) -> QWidget:
        self.info_talhao = QLabel()
        self.info_talhao.setWordWrap(True)
        formulario = QFormLayout()
        formulario.addRow("Talhão", self.info_talhao)
        for coluna, rotulo in (("dt_visita", "Data da visita"), ("responsavel_registo", "Técnico"),
                               ("clone", "Clone"), ("idade", "Idade (anos)")):
            self.campos[coluna] = QLineEdit()
            formulario.addRow(rotulo, self.campos[coluna])
        pagina = QWidget()
        pagina.setLayout(formulario)
        return pagina

    def _pagina_formulario(self, campos: list[Campo], ajuda: bool) -> QWidget:
        formulario = QFormLayout()
        for campo in campos:
            self.campos[campo.coluna] = _widget(campo)
            formulario.addRow(campo.rotulo, self.campos[campo.coluna])
        conteudo = QWidget()
        conteudo.setLayout(formulario)
        rolar = QScrollArea()
        rolar.setWidgetResizable(True)
        rolar.setWidget(conteudo)
        if not ajuda:
            return rolar
        self.ajuda = QLabel()
        self.ajuda.setWordWrap(True)
        self.ajuda.setFixedWidth(320)
        self.ajuda.setStyleSheet("background: transparent;")
        lado = QScrollArea()
        lado.setWidgetResizable(True)
        lado.setWidget(self.ajuda)
        lado.setFixedWidth(340)
        pagina = QWidget()
        linha = QHBoxLayout(pagina)
        linha.addWidget(rolar, 1)
        linha.addWidget(lado)
        return pagina

    def _pagina_fotos(self) -> QWidget:
        botao = QPushButton("+ Adicionar fotografia")
        botao.clicked.connect(self._escolher_foto)
        self.lista_fotos = QListWidget()
        self.barras: dict[str, QProgressBar] = {}
        barras = QFormLayout()
        for classe in CLASSES:
            barra = QProgressBar(maximum=100, value=0)
            barra.setFormat("%p%")
            self.barras[classe] = barra
            barras.addRow(classe, barra)
        self.estado_classificacao = QLabel("Adicione uma fotografia da folha para a classificar.")
        self.estado_classificacao.setProperty("class", "suave")
        pagina = QWidget()
        disposicao = QVBoxLayout(pagina)
        disposicao.addWidget(botao)
        disposicao.addWidget(self.lista_fotos, 1)
        disposicao.addWidget(QLabel("Classificação da imagem (modelo experimental)"))
        disposicao.addLayout(barras)
        disposicao.addWidget(self.estado_classificacao)
        return pagina

    def _pagina_resultado(self) -> QWidget:
        self.texto_chave = QLabel()
        self.texto_chave.setWordWrap(True)
        formulario = QFormLayout()
        formulario.addRow("Chave dicotómica", self.texto_chave)
        for campo in SECOES[2].campos:
            self.campos[campo.coluna] = _widget(campo)
            formulario.addRow(campo.rotulo, self.campos[campo.coluna])
        pagina = QWidget()
        pagina.setLayout(formulario)
        return pagina

    # Behaviour -----------------------------------------------------------------------------------
    def abrir(self, id_visita: str) -> None:
        self._visita = self._arm.visita(id_visita)
        parcela = next(iter(self._arm.linhas("parcelas_talhoes", id_parcela=self._visita["id_parcela"])), {})
        nome = " · ".join(str(x) for x in (parcela.get("dcr_ext_14"), parcela.get("cod_talhao")) if x)
        self.titulo.setText(f"Visita · {nome or self._visita['id_parcela']}")
        self.info_talhao.setText(nome or self._visita["id_parcela"])
        for coluna, widget in self.campos.items():
            _escrever(widget, self._visita.get(coluna))
        self._mostrar_ajuda()
        self.lista_fotos.clear()
        for foto in self._arm.fotos_da_visita(id_visita):
            self.lista_fotos.addItem(foto.get("filename") or foto["id_foto"])
        self._mostrar_probabilidades(self._visita.get("_imagem"))
        resultado = self._motor.avaliar(self._visita)
        self.texto_chave.setText(resultado.resultado if resultado.disponivel else TEXTO_CHAVE_PENDENTE)
        self._ir(0, guardar=False)

    def _mostrar_ajuda(self) -> None:
        sintomas = sorted(self._arm.linhas("sintomas_nutrientes"), key=lambda s: (s.get("nutriente") or "", s.get("ordem") or 0))
        if not sintomas:
            self.ajuda.setText("<i>Sem guia de sintomas descarregado.</i>")
            return
        blocos, atual = [], None
        for s in sintomas:
            if s.get("nutriente") != atual:
                atual = s.get("nutriente")
                blocos.append(f"<p><b>{escape(str(atual))}</b> · {escape(str(s.get('primeiros_sintomas') or ''))}</p>")
            blocos.append(f"• {escape(str(s.get('sintoma') or ''))}<br>")
        self.ajuda.setText("<h3>Guia de sintomas (RAIZ, 2019)</h3>" + "".join(blocos))

    def mostrar_passo(self, indice: int) -> None:
        self._ir(indice)

    def _ir(self, indice: int, guardar: bool = True) -> None:
        if not 0 <= indice < len(PASSOS):
            return
        if guardar:
            self.guardar()
        self.passos.setCurrentIndex(indice)
        self.passo_rotulo.setText(f"Passo {indice + 1} de {len(PASSOS)} · {PASSOS[indice]}")
        self.botao_anterior.setEnabled(indice > 0)
        self.botao_seguinte.setEnabled(indice < len(PASSOS) - 1)

    def _recolher(self) -> dict:
        for coluna, widget in self.campos.items():
            self._visita[coluna] = _ler(widget)
        return self._visita

    def guardar(self) -> None:
        if self._visita is None:
            return
        estado = self._visita.get("_estado", "rascunho")
        self._arm.guardar_visita(self._recolher(), "rascunho" if estado == "rascunho" else "pendente")

    def _concluir(self) -> None:
        if self._visita is None:
            return
        self._arm.guardar_visita(self._recolher(), "pendente")
        self._visita["_estado"] = "pendente"
        self.concluida.emit(self._visita["id_visita_verif_carencia"])

    def _escolher_foto(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Escolher fotografia", "", "Imagens (*.jpg *.jpeg *.png *.tif *.tiff)")
        if caminho:
            self.adicionar_foto(Path(caminho))

    def adicionar_foto(self, ficheiro: Path) -> None:
        if self._visita is None:
            return
        pasta = self._pasta_fotos or Path.home() / "EucaNutri" / "fotos"
        id_visita = self._visita["id_visita_verif_carencia"]
        try:
            foto, destino = importar_foto(ficheiro, id_visita, pasta)
        except FormatoNaoSuportado as erro:
            self.estado_classificacao.setText(str(erro))
            return
        self._arm.guardar_foto(foto, destino, "pendente")
        self.lista_fotos.addItem(foto["filename"])
        self.estado_classificacao.setText("A classificar…")
        tarefa = _Classificar(self._classificador, foto["id_foto"], id_visita, destino)
        # Bound slots of this widget: Qt delivers the worker's signals on the GUI thread.
        tarefa.sinais.pronto.connect(self._classificada)
        tarefa.sinais.falhou.connect(self._falhou_classificacao)
        self._tarefas.append(tarefa)
        QThreadPool.globalInstance().start(tarefa)

    def _classificada(self, _id_foto: str, probabilidades: dict, id_visita: str) -> None:
        aberta = self._visita is not None and self._visita["id_visita_verif_carencia"] == id_visita
        if aberta:
            self._visita["_imagem"] = probabilidades
            self.guardar()
            self._mostrar_probabilidades(probabilidades)
            return
        visita = self._arm.visita(id_visita)  # the technician moved to another visit meanwhile
        if visita is not None:
            visita["_imagem"] = probabilidades
            self._arm.guardar_visita(visita, visita["_estado"])

    def _falhou_classificacao(self, _id_foto: str, mensagem: str) -> None:
        self.estado_classificacao.setText(mensagem)

    def hideEvent(self, evento) -> None:
        # Leaving through the sidebar or closing the window keeps the current page.
        self.guardar()
        super().hideEvent(evento)

    def _mostrar_probabilidades(self, probabilidades: dict | None) -> None:
        for classe, barra in self.barras.items():
            barra.setValue(round(100 * (probabilidades or {}).get(classe, 0)))
        if probabilidades:
            topo = max(probabilidades, key=probabilidades.get)
            self.estado_classificacao.setText(f"Classe mais provável: {topo} ({probabilidades[topo]:.0%}). Não confirma uma carência.")
