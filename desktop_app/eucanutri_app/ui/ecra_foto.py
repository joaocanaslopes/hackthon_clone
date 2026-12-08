"""Analyse a leaf photo with the team's model, without creating a visit; optionally keep it in a visit."""
from collections.abc import Callable
from html import escape
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QCheckBox, QComboBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QProgressBar,
                               QPushButton, QVBoxLayout, QWidget)

from eucanutri_app.classificador.modelo import CLASSES, FormatoNaoSuportado
from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.ui.icones import icone, pixmap
from eucanutri_app.ui.inicio import nome_propriedade
from eucanutri_app.ui.tema import AMBAR, VERDE

NOMES = {"B": "Boro (B)", "K": "Potássio (K)", "N": "Azoto (N)", "P": "Fósforo (P)",
         "normal": "Sem sinais de carência", "não nutricional": "Problema não nutricional"}
EXTENSOES = "Imagens (*.jpg *.jpeg *.png *.tif *.tiff)"


class _Sinais(QObject):
    pronto = Signal(str, dict)
    falhou = Signal(str, str)


class _Classificar(QRunnable):
    def __init__(self, classificador, caminho: Path):
        super().__init__()
        self.sinais = _Sinais()
        self._classificador, self._caminho = classificador, caminho

    def run(self):
        try:
            self.sinais.pronto.emit(str(self._caminho), self._classificador.classificar(self._caminho))
        except FormatoNaoSuportado:
            self.sinais.falhou.emit(str(self._caminho), "Formato de imagem não suportado (use JPG ou PNG).")
        except Exception as erro:
            self.sinais.falhou.emit(str(self._caminho), f"Não foi possível analisar a foto: {erro}")


def _titulo_passo(numero: str, texto: str, ajuda: str = "") -> QWidget:
    """A numbered step label of the design: a green disc with the number, the step title and a small hint under it."""
    caixa = QWidget(objectName="transparente")
    disco = QLabel(numero)
    disco.setFixedSize(26, 26)
    disco.setAlignment(Qt.AlignCenter)
    disco.setStyleSheet(f"background: {VERDE}; color: white; border-radius: 13px; font-weight: 700;")
    rotulo = QLabel(texto)
    rotulo.setStyleSheet("font-weight: 700; font-size: 10.5pt; color: #17231D;")
    textos = QVBoxLayout()
    textos.setSpacing(1)
    textos.addWidget(rotulo)
    if ajuda:
        pequeno = QLabel(ajuda)
        pequeno.setProperty("class", "pequeno")
        pequeno.setWordWrap(True)
        textos.addWidget(pequeno)
    linha = QHBoxLayout(caixa)
    linha.setContentsMargins(0, 0, 0, 0)
    linha.setSpacing(10)
    linha.addWidget(disco, 0, Qt.AlignTop)
    linha.addLayout(textos, 1)
    return caixa


def _filete() -> QFrame:
    linha = QFrame()
    linha.setFixedHeight(1)
    linha.setStyleSheet("background: #E8ECEA;")
    return linha


class ListaSintomas(QWidget):
    """Step 3: the RAIZ guide symptoms of the most likely class, as checkboxes the technician ticks in the field."""

    def __init__(self, parent=None):
        super().__init__(parent, objectName="transparente")
        self._caixas: list[QCheckBox] = []
        self._linhas: list[QWidget] = []
        self._textos: list[str] = []
        self._vazio = QLabel("Os sintomas a confirmar aparecem depois da análise.")
        self._vazio.setProperty("class", "suave")
        self._vazio.setWordWrap(True)
        self._fonte = QLabel()
        self._fonte.setProperty("class", "pequeno")
        self._disposicao = QVBoxLayout(self)
        self._disposicao.setContentsMargins(0, 0, 0, 0)
        self._disposicao.setSpacing(0)
        self._disposicao.addWidget(self._vazio)

    def definir(self, nome: str, sintomas: list[str]) -> None:
        self.clear()
        if not sintomas:
            self._vazio.setText(f"Sem sintomas descritos no guia para {nome}.")
            return
        self._vazio.hide()
        for texto in sintomas:
            linha = QFrame(objectName="linhaSintoma")
            linha.setStyleSheet("QFrame#linhaSintoma { border: none; border-top: 1px solid #EDF0EE; background: transparent; }")
            caixa = QCheckBox()
            rotulo = QLabel(texto)
            rotulo.setWordWrap(True)
            rotulo.mousePressEvent = lambda _e, c=caixa: c.toggle()  # the text toggles too, as a <label> would
            disposicao = QHBoxLayout(linha)
            disposicao.setContentsMargins(0, 10, 0, 10)
            disposicao.setSpacing(10)
            disposicao.addWidget(caixa, 0, Qt.AlignTop)
            disposicao.addWidget(rotulo, 1)
            self._caixas.append(caixa)
            self._linhas.append(linha)
            self._textos.append(texto)
            self._disposicao.addWidget(linha)
        self._fonte.setText(f"Sintomas de {nome} · guia RAIZ 2019")
        self._disposicao.addWidget(self._fonte)
        self._fonte.show()

    def clear(self) -> None:
        for linha in self._linhas:
            linha.setParent(None)
            linha.deleteLater()
        self._caixas, self._linhas, self._textos = [], [], []
        self._fonte.hide()
        self._vazio.setText("Os sintomas a confirmar aparecem depois da análise.")
        self._vazio.show()

    def marcados(self) -> list[str]:
        return [t for c, t in zip(self._caixas, self._textos) if c.isChecked()]

    def text(self) -> str:
        return "\n".join(self._textos)


class LinhaBarra(QWidget):
    """One class of the model's answer: "1. Fósforo (P)" with its percentage, and a thin bar under it."""

    def __init__(self, classe: str, barra: QProgressBar):
        super().__init__(objectName="transparente")
        self.nome = QLabel(NOMES[classe])
        self.percentagem = QLabel()
        self.percentagem.setStyleSheet("font-weight: 700;")
        cima = QHBoxLayout()
        cima.addWidget(self.nome, 1)
        cima.addWidget(self.percentagem)
        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(0, 4, 0, 4)
        disposicao.setSpacing(4)
        disposicao.addLayout(cima)
        disposicao.addWidget(barra)


class EcraAnalisarFoto(QWidget):
    """Laid out as the Figma Make photo page: an intro with the AI badge, then three numbered cards (photo, model
    result, symptoms to confirm) and an action bar along the bottom."""
    titulo_pagina, antetitulo = "Analisar uma fotografia", "Modelo experimental"

    def __init__(self, armazenamento: Armazenamento, classificador,
                 ao_guardar_em_visita: Callable[[Path, dict, str], None]):
        super().__init__()
        self._arm, self._classificador, self._ao_guardar = armazenamento, classificador, ao_guardar_em_visita
        self._caminho: Path | None = None
        self._probabilidades: dict | None = None
        self._tarefas = []
        self.setAcceptDrops(True)

        # --- intro ---
        selo = QLabel("✦  Apoio por inteligência artificial")
        selo.setStyleSheet("color: #5B4BA8; background: #F2EFFB; border: 1px solid #D8D0F2; border-radius: 10px;"
                           " padding: 3px 10px; font-size: 8pt; font-weight: 700;")
        titulo = QLabel("Identifique sinais visuais numa folha")
        titulo.setStyleSheet("font-size: 15pt; font-weight: 700; color: #17231D;")
        explicacao = QLabel("O resultado é uma hipótese de apoio. Confirme sempre os sintomas e o contexto no terreno.")
        explicacao.setWordWrap(True)
        explicacao.setProperty("class", "suave")

        # --- 1: photo ---
        self.botao_escolher = QPushButton("Escolher foto…")
        self.botao_escolher.setIcon(icone("carregar", "#2778B8"))
        self.botao_escolher.clicked.connect(self._escolher)
        self.previa = QLabel()
        self.previa.setAlignment(Qt.AlignCenter)
        self.previa.setMinimumSize(280, 260)
        self.previa.setStyleSheet("background: #F7FBF8; border: 1.5px dashed #9CCBAE; border-radius: 7px;"
                                  " color: #687771;")
        self.previa.setText("Arraste uma fotografia para aqui\nou use «Escolher foto…» · JPG ou PNG")
        self.talhao = QComboBox()
        self.talhao.addItem("Escolha o talhão…", None)
        for p in sorted(self._arm.linhas("parcelas_talhoes"), key=lambda p: (str(p.get("dcr_ext_14")), str(p.get("cod_talhao")))):
            self.talhao.addItem(f"{nome_propriedade(p.get('dcr_ext_14'))} · {p.get('cod_talhao')}", p["id_parcela"])
        self.talhao.currentIndexChanged.connect(lambda _: self._atualizar_botao())
        rotulo_talhao = QLabel("Talhão associado")
        rotulo_talhao.setStyleSheet("font-weight: 700;")
        meta = QHBoxLayout()
        meta.addWidget(rotulo_talhao)
        meta.addWidget(self.talhao, 1)
        cartao_foto = QFrame(objectName="secao")
        coluna_foto = QVBoxLayout(cartao_foto)
        coluna_foto.setContentsMargins(18, 16, 18, 16)
        coluna_foto.setSpacing(12)
        coluna_foto.addWidget(_titulo_passo("1", "Fotografia da folha", "Use uma imagem nítida, com luz natural e fundo simples."))
        coluna_foto.addWidget(self.previa, 1)
        coluna_foto.addWidget(self.botao_escolher)
        coluna_foto.addWidget(_filete())
        coluna_foto.addLayout(meta)

        # --- 2: model result ---
        self.aguardar = QLabel("O resultado aparece aqui depois de escolher uma foto.")
        self.aguardar.setProperty("class", "suave")
        self.aguardar.setWordWrap(True)
        self.resultado = QLabel()
        self.resultado.setWordWrap(True)
        self.resultado.setTextFormat(Qt.RichText)
        self.barras: dict[str, QProgressBar] = {}
        self._linhas_barras: dict[str, LinhaBarra] = {}
        self.caixa_barras = QWidget(objectName="transparente")
        self._disposicao_barras = QVBoxLayout(self.caixa_barras)
        self._disposicao_barras.setContentsMargins(0, 4, 0, 4)
        self._disposicao_barras.setSpacing(2)
        for classe in CLASSES:
            barra = QProgressBar(maximum=100, value=0)
            barra.setTextVisible(False)
            barra.setFixedHeight(7)
            self.barras[classe] = barra
            self._linhas_barras[classe] = LinhaBarra(classe, barra)
            self._disposicao_barras.addWidget(self._linhas_barras[classe])
        self.caixa_barras.hide()  # no bars before a photo is classified: an empty bar reads as a result
        nota = QFrame(objectName="notaModelo")
        nota.setStyleSheet("QFrame#notaModelo { background: #FFF7E9; border: 1px solid #EED7AD; border-radius: 6px; }")
        icone_nota = QLabel()
        icone_nota.setPixmap(pixmap("alerta", AMBAR, 16))
        texto_nota = QLabel("<b>Modelo experimental</b><br>Treinado com 85 fotografias. Não substitui a análise "
                            "laboratorial nem a avaliação técnica.")
        texto_nota.setWordWrap(True)
        texto_nota.setStyleSheet("color: #7A4A15; font-size: 8.5pt;")
        linha_nota = QHBoxLayout(nota)
        linha_nota.setContentsMargins(12, 10, 12, 10)
        linha_nota.setSpacing(10)
        linha_nota.addWidget(icone_nota, 0, Qt.AlignTop)
        linha_nota.addWidget(texto_nota, 1)
        cartao_resultado = QFrame(objectName="secao")
        coluna_resultado = QVBoxLayout(cartao_resultado)
        coluna_resultado.setContentsMargins(18, 16, 18, 16)
        coluna_resultado.setSpacing(12)
        coluna_resultado.addWidget(_titulo_passo("2", "Resultado do modelo", "Classes ordenadas por probabilidade."))
        coluna_resultado.addWidget(self.aguardar)
        coluna_resultado.addWidget(self.resultado)
        coluna_resultado.addWidget(self.caixa_barras)
        coluna_resultado.addStretch(1)
        coluna_resultado.addWidget(nota)

        # --- 3: symptoms ---
        self.sintomas = ListaSintomas()
        cartao_sintomas = QFrame(objectName="secao")
        coluna_sintomas = QVBoxLayout(cartao_sintomas)
        coluna_sintomas.setContentsMargins(18, 16, 18, 16)
        coluna_sintomas.setSpacing(12)
        coluna_sintomas.addWidget(_titulo_passo("3", "Sintomas a confirmar no terreno", "Selecione o que observa antes de guardar."))
        coluna_sintomas.addWidget(self.sintomas)
        coluna_sintomas.addStretch(1)

        cartoes = QHBoxLayout()
        cartoes.setSpacing(14)
        for cartao, peso in ((cartao_foto, 11), (cartao_resultado, 10), (cartao_sintomas, 10)):
            cartao.setMinimumWidth(260)
            cartoes.addWidget(cartao, peso)

        # --- action bar ---
        self.estado = QLabel()
        self.estado.setStyleSheet(f"color: {VERDE}; font-weight: 700;")
        self.botao_guardar = QPushButton("Guardar numa visita")
        self.botao_guardar.setProperty("class", "primario")
        self.botao_guardar.setIcon(icone("guardar", "#FFFFFF"))
        self.botao_guardar.clicked.connect(self._guardar)
        barra_acoes = QFrame(objectName="secao")
        linha_acoes = QHBoxLayout(barra_acoes)
        linha_acoes.setContentsMargins(18, 10, 18, 10)
        linha_acoes.addWidget(self.estado, 1)
        linha_acoes.addWidget(self.botao_guardar)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(28, 22, 28, 20)
        disposicao.setSpacing(10)
        disposicao.addWidget(selo, 0, Qt.AlignLeft)
        disposicao.addWidget(titulo)
        disposicao.addWidget(explicacao)
        disposicao.addSpacing(6)
        disposicao.addLayout(cartoes, 1)
        disposicao.addWidget(barra_acoes)
        self._atualizar_botao()

    def escolher_talhao(self, id_parcela: str) -> None:
        indice = self.talhao.findData(id_parcela)
        if indice >= 0:
            self.talhao.setCurrentIndex(indice)

    def _atualizar_botao(self) -> None:
        self.botao_guardar.setEnabled(self._probabilidades is not None and self.talhao.currentData() is not None)
        if self._probabilidades is None:
            self.estado.setText("")
        elif self.talhao.currentData() is None:
            self.estado.setText("✓  Análise concluída · escolha o talhão para guardar")
        else:
            self.estado.setText("✓  Análise concluída")

    def _escolher(self) -> None:
        caminho, _ = QFileDialog.getOpenFileName(self, "Escolher foto da folha", "", EXTENSOES)
        if caminho:
            self.analisar(Path(caminho))

    def dragEnterEvent(self, evento):
        if evento.mimeData().hasUrls():
            evento.acceptProposedAction()

    def dropEvent(self, evento):
        urls = evento.mimeData().urls()
        if urls:
            self.analisar(Path(urls[0].toLocalFile()))

    def analisar(self, caminho: Path) -> None:
        self._caminho, self._probabilidades = Path(caminho), None
        self.aguardar.hide()
        self._atualizar_botao()
        try:
            with Image.open(self._caminho) as imagem:
                imagem.verify()
        except (UnidentifiedImageError, OSError):
            self.previa.setText("Sem pré-visualização")
            self.resultado.setText("Formato de imagem não suportado (use JPG ou PNG).")
            return
        imagem = QPixmap(str(caminho))
        if imagem.isNull():
            self.previa.setText("Sem pré-visualização")
        else:
            self.previa.setPixmap(imagem.scaled(self.previa.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.caixa_barras.hide()
        self.sintomas.clear()
        self.resultado.setText("A analisar…")
        tarefa = _Classificar(self._classificador, self._caminho)
        tarefa.sinais.pronto.connect(self._pronto)
        tarefa.sinais.falhou.connect(self._falhou)
        self._tarefas = [tarefa]
        QThreadPool.globalInstance().start(tarefa)

    def _pronto(self, caminho: str, probabilidades: dict) -> None:
        if self._caminho is None or str(self._caminho) != caminho:
            return  # a newer photo was chosen meanwhile
        self._probabilidades = probabilidades
        ordem = sorted(self.barras, key=lambda c: -probabilidades.get(c, 0))
        for classe in ordem:  # ranked, most likely first
            self._disposicao_barras.removeWidget(self._linhas_barras[classe])
        for posicao, classe in enumerate(ordem, start=1):
            linha, barra = self._linhas_barras[classe], self.barras[classe]
            valor = round(100 * probabilidades.get(classe, 0))
            barra.setValue(valor)
            barra.setProperty("topo", posicao == 1)
            barra.setStyleSheet("" if posicao == 1 else "QProgressBar::chunk { background: #B9C3BE; }")
            linha.nome.setText(f"{posicao}. {NOMES[classe]}")
            linha.nome.setStyleSheet("font-weight: 700;" if posicao == 1 else "color: #44524C;")
            linha.percentagem.setText(f"{valor}%")
            self._disposicao_barras.addWidget(linha)
        self.caixa_barras.show()
        topo = max(probabilidades, key=probabilidades.get)
        self.resultado.setText("<table cellspacing='0' cellpadding='12' width='100%'><tr><td bgcolor='#EFF7F3'>"
                               "<span style='font-size:8pt; font-weight:700; color:#1C7840'>✦ HIPÓTESE MAIS PROVÁVEL</span><br>"
                               f"<span style='font-size:15pt; font-weight:700'>{escape(NOMES[topo])}</span>"
                               f"<span style='font-size:15pt; font-weight:700; color:#1C7840'>"
                               f"&nbsp;&nbsp;{probabilidades[topo]:.0%}</span><br>"
                               f"<span style='color:#687771'>Classe do modelo: {escape(topo)}</span>"
                               "</td></tr></table>")
        guia = sorted((s for s in self._arm.linhas("sintomas_nutrientes") if s.get("nutriente") == topo),
                      key=lambda s: s.get("ordem") or 0)
        self.sintomas.definir(NOMES[topo], [str(s.get("sintoma") or "") for s in guia])
        self._atualizar_botao()

    def _falhou(self, caminho: str, mensagem: str) -> None:
        if self._caminho is not None and str(self._caminho) == caminho:
            self.resultado.setText(escape(mensagem))
            self._atualizar_botao()

    def _guardar(self) -> None:
        if self._caminho and self._probabilidades and self.talhao.currentData():
            self._ao_guardar(self._caminho, self._probabilidades, self.talhao.currentData())
