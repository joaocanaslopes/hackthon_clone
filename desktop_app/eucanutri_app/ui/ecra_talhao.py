"""One stand: a large satellite map (like QGIS) with the history cards beside it."""
from collections.abc import Callable
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.meus_talhoes import alternar_favorito, favoritos
from eucanutri_app.dominio.talhao import ResumoTalhao, resumo_talhao
from eucanutri_app.ui.cartoes import Cartao, chip_classe
from eucanutri_app.ui.mapa import geojson_talhao
from eucanutri_app.ui.tema import VERDE

REGIME = {2: "1.ª rotação", 3: "Talhadia"}
SEM_DADOS = '<span style="color:#6B7770">sem dados</span>'


def rotulo_talhao(p: dict) -> str:
    return " · ".join(str(x) for x in (p.get("dcr_ext_14"), p.get("cod_talhao"), p.get("regiao")) if x)


def linhas_medicoes(medicoes) -> str:
    if not medicoes or all(m.valor is None for m in medicoes):
        return SEM_DADOS
    data = next((m.data for m in medicoes if m.data), None)
    linhas = [f"<b>{m.nutriente}</b> {'' if m.valor is None else f'{m.valor:g} {m.unidade}'} · {chip_classe(m.classe)}"
              for m in medicoes]
    return "<br>".join(linhas) + f'<br><span style="color:#6B7770">{data or "sem data"}</span>'


class EcraTalhao(QWidget):
    def __init__(self, armazenamento: Armazenamento, ao_nova_visita: Callable[[str], None],
                 ao_analisar_foto: Callable[[str], None], ao_voltar: Callable[[], None],
                 com_mapa: bool = True, online: Callable[[], bool] = lambda: True):
        super().__init__()
        self._arm, self._online = armazenamento, online
        self._atual: str | None = None

        self.botao_voltar = QPushButton("← Voltar")
        self.botao_voltar.clicked.connect(ao_voltar)
        self.titulo = QLabel()
        self.titulo.setStyleSheet("font-size: 16pt; font-weight: 600;")
        self.subtitulo = QLabel()
        self.subtitulo.setProperty("class", "suave")
        self.botao_estrela = QPushButton()
        self.botao_estrela.clicked.connect(self._alternar)
        self.botao_foto = QPushButton("📷 Analisar foto")
        self.botao_foto.clicked.connect(lambda: self._atual and ao_analisar_foto(self._atual))
        self.botao_nova_visita = QPushButton("+ Nova visita")
        self.botao_nova_visita.setProperty("class", "primario")
        self.botao_nova_visita.clicked.connect(lambda: self._atual and ao_nova_visita(self._atual))
        textos = QVBoxLayout()
        textos.setSpacing(0)
        textos.addWidget(self.titulo)
        textos.addWidget(self.subtitulo)
        cabecalho = QHBoxLayout()
        cabecalho.addWidget(self.botao_voltar, 0, Qt.AlignTop)
        cabecalho.addSpacing(8)
        cabecalho.addLayout(textos, 1)
        for botao in (self.botao_estrela, self.botao_foto, self.botao_nova_visita):
            cabecalho.addWidget(botao, 0, Qt.AlignTop)

        self.cartao_folha = Cartao("Análise foliar")
        self.cartao_solo = Cartao("Análise de solo")
        self.cartao_contexto = Cartao("Contexto externo")
        self.cartao_diagnoses = Cartao("Diagnoses visuais (RAIZ)")
        self.cartao_fotos = Cartao("Fotografias")
        self.cartao_visitas = Cartao("Visitas de diagnóstico")
        coluna = QVBoxLayout()
        coluna.setSpacing(10)
        for cartao in (self.cartao_folha, self.cartao_solo, self.cartao_contexto,
                       self.cartao_diagnoses, self.cartao_fotos, self.cartao_visitas):
            coluna.addWidget(cartao)
        coluna.addStretch(1)
        lado = QWidget()
        lado.setLayout(coluna)
        rolar = QScrollArea()
        rolar.setWidgetResizable(True)
        rolar.setWidget(lado)
        rolar.setMinimumWidth(340)
        rolar.setMaximumWidth(420)

        corpo = QHBoxLayout()
        corpo.setSpacing(12)
        self.mapa = None
        if com_mapa:
            from eucanutri_app.ui.mapa import MapaTalhao

            self.mapa = MapaTalhao()
            corpo.addWidget(self.mapa, 1)
        else:
            corpo.addStretch(1)
        corpo.addWidget(rolar)

        disposicao = QVBoxLayout(self)
        disposicao.setContentsMargins(16, 12, 16, 12)
        disposicao.addLayout(cabecalho)
        disposicao.addLayout(corpo, 1)

    def abrir(self, id_parcela: str) -> None:
        self._atual = id_parcela
        resumo = resumo_talhao(self._arm, id_parcela)
        p = resumo.parcela
        self.titulo.setText(rotulo_talhao(p) or id_parcela)
        detalhes = [REGIME.get(p.get("cd_regime"), ""), f"{p['area_ha']:.1f} ha" if p.get("area_ha") else "",
                    f"clone {p['clone']}" if p.get("clone") else "", f"{p['idade']:g} anos" if p.get("idade") else ""]
        self.subtitulo.setText(" · ".join(d for d in detalhes if d))
        self._mostrar_estrela(id_parcela in favoritos(self._arm))
        self._preencher(resumo)
        if self.mapa is not None:
            self.mapa.mostrar(geojson_talhao(p, resumo.fotos), self._online())

    def _mostrar_estrela(self, marcado: bool) -> None:
        self.botao_estrela.setText("★ Meu talhão" if marcado else "☆ Marcar")
        self.botao_estrela.setStyleSheet(f"color: {'#B7860B' if marcado else VERDE};")

    def _alternar(self) -> None:
        if self._atual:
            self._mostrar_estrela(alternar_favorito(self._arm, self._atual))

    def _preencher(self, r: ResumoTalhao) -> None:
        folha = linhas_medicoes(r.folha)
        if r.carencias_folha:
            folha += f'<br><b style="color:#C0392B">Em carência: {", ".join(r.carencias_folha)}</b>'
        self.cartao_folha.definir_html(folha)
        self.cartao_solo.definir_html(linhas_medicoes(r.solo))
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
            self.cartao_diagnoses.definir_html(SEM_DADOS)
        n = len(r.fotos)
        self.cartao_fotos.definir_html(f"{n} fotografia(s) histórica(s), marcadas no mapa" if n else SEM_DADOS)
        if r.visitas:
            linhas = [f"{str(v.get('dt_visita') or '')[:10]} · {escape(str(v.get('responsavel_registo') or '—'))} · "
                      f"{v.get('_estado', 'QField')}" for v in r.visitas[-5:]]
            self.cartao_visitas.definir_html("<br>".join(linhas))
        else:
            self.cartao_visitas.definir_html('<span style="color:#6B7770">sem visitas</span>')
