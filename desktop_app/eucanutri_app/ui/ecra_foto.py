"""Analyse a leaf photo with the team's model, without creating a visit; optionally keep it in a visit."""
from collections.abc import Callable
from html import escape
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from PySide6.QtCore import QObject, QRunnable, Qt, QThreadPool, Signal
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QComboBox, QFileDialog, QFormLayout, QFrame, QHBoxLayout, QLabel, QProgressBar,
                               QPushButton, QVBoxLayout, QWidget)

from eucanutri_app.classificador.modelo import CLASSES, FormatoNaoSuportado
from eucanutri_app.dados.armazenamento import Armazenamento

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


class EcraAnalisarFoto(QWidget):
    def __init__(self, armazenamento: Armazenamento, classificador,
                 ao_guardar_em_visita: Callable[[Path, dict, str], None]):
        super().__init__()
        self._arm, self._classificador, self._ao_guardar = armazenamento, classificador, ao_guardar_em_visita
        self._caminho: Path | None = None
        self._probabilidades: dict | None = None
        self._tarefas = []
        self.setAcceptDrops(True)

        titulo = QLabel("Analisar foto")
        titulo.setStyleSheet("font-size: 18pt; font-weight: 600;")
        explicacao = QLabel("Escolha ou arraste uma foto da folha. O modelo treinado pela equipa indica a carência "
                            "mais provável. É uma ajuda: confirme sempre com a observação e as análises.")
        explicacao.setWordWrap(True)
        explicacao.setProperty("class", "suave")
        self.botao_escolher = QPushButton("📷 Escolher foto…")
        self.botao_escolher.setProperty("class", "primario")
        self.botao_escolher.clicked.connect(self._escolher)

        self.previa = QLabel("Sem foto")
        self.previa.setAlignment(Qt.AlignCenter)
        self.previa.setMinimumSize(360, 300)
        self.previa.setFrameShape(QFrame.StyledPanel)
        self.previa.setStyleSheet("background: #E9EEE8; border-radius: 10px; color: #6B7770;")

        self.resultado = QLabel()
        self.resultado.setWordWrap(True)
        self.resultado.setTextFormat(Qt.RichText)
        self.barras: dict[str, QProgressBar] = {}
        barras = QFormLayout()
        for classe in CLASSES:
            barra = QProgressBar(maximum=100, value=0)
            barra.setFormat("%p%")
            self.barras[classe] = barra
            barras.addRow(NOMES[classe], barra)
        self.sintomas = QLabel()
        self.sintomas.setWordWrap(True)
        self.sintomas.setTextFormat(Qt.RichText)

        self.talhao = QComboBox()
        self.talhao.addItem("Escolha o talhão…", None)
        for p in sorted(self._arm.linhas("parcelas_talhoes"), key=lambda p: (str(p.get("dcr_ext_14")), str(p.get("cod_talhao")))):
            self.talhao.addItem(f"{p.get('dcr_ext_14')} · {p.get('cod_talhao')}", p["id_parcela"])
        self.talhao.currentIndexChanged.connect(lambda _: self._atualizar_botao())
        self.botao_guardar = QPushButton("Guardar numa visita")
        self.botao_guardar.clicked.connect(self._guardar)
        guardar = QHBoxLayout()
        guardar.addWidget(self.talhao, 1)
        guardar.addWidget(self.botao_guardar)

        direita = QVBoxLayout()
        direita.addWidget(self.resultado)
        direita.addLayout(barras)
        direita.addWidget(self.sintomas)
        direita.addStretch(1)
        direita.addLayout(guardar)
        esquerda = QVBoxLayout()
        esquerda.addWidget(self.botao_escolher)
        esquerda.addWidget(self.previa, 1)
        corpo = QHBoxLayout()
        corpo.addLayout(esquerda, 1)
        corpo.addLayout(direita, 1)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(20, 16, 20, 16)
        disposicao.addWidget(titulo)
        disposicao.addWidget(explicacao)
        disposicao.addLayout(corpo, 1)
        self._atualizar_botao()

    def escolher_talhao(self, id_parcela: str) -> None:
        indice = self.talhao.findData(id_parcela)
        if indice >= 0:
            self.talhao.setCurrentIndex(indice)

    def _atualizar_botao(self) -> None:
        self.botao_guardar.setEnabled(self._probabilidades is not None and self.talhao.currentData() is not None)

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
        for barra in self.barras.values():
            barra.setValue(0)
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
        for classe, barra in self.barras.items():
            barra.setValue(round(100 * probabilidades.get(classe, 0)))
        topo = max(probabilidades, key=probabilidades.get)
        self.resultado.setText(f"<span style='font-size:15pt; font-weight:600; color:#2E6B3F'>{escape(NOMES[topo])}</span>"
                               f"<br>Classe mais provável: <b>{escape(topo)}</b> ({probabilidades[topo]:.0%})"
                               "<br><span style='color:#6B7770'>Modelo experimental, treinado com 85 fotografias. "
                               "Não confirma uma carência.</span>")
        guia = sorted((s for s in self._arm.linhas("sintomas_nutrientes") if s.get("nutriente") == topo),
                      key=lambda s: s.get("ordem") or 0)
        if guia:
            self.sintomas.setText(f"<b>Sintomas de {escape(NOMES[topo])} a confirmar no campo (guia RAIZ 2019)</b><br>"
                                  + "<br>".join(f"• {escape(str(s.get('sintoma') or ''))}" for s in guia))
        self._atualizar_botao()

    def _falhou(self, caminho: str, mensagem: str) -> None:
        if self._caminho is not None and str(self._caminho) == caminho:
            self.resultado.setText(escape(mensagem))
            self._atualizar_botao()

    def _guardar(self) -> None:
        if self._caminho and self._probabilidades and self.talhao.currentData():
            self._ao_guardar(self._caminho, self._probabilidades, self.talhao.currentData())
