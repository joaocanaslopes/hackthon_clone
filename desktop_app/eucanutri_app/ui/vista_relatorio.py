"""On-screen rendering of a Relatorio, set as an analysis certificate: a ruled identification block, every lab value
on its Fabres class band, and the result stamped as a hypothesis for field confirmation."""
from html import escape

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTextBrowser

from eucanutri_app.relatorio.montar import TEXTO_CHAVE_PENDENTE, Relatorio
from eucanutri_app.ui.tema import (BRANCO, CASTANHO, COR_SUAVE, FERRUGEM, LETRA_TITULO, VERDE, VERDE_ESCURO, ROXO, TINTA,
                                   TINTA_SEM_DADOS,
                                   TINTAS_CLASSE)

CLASSES = ("Muito baixa", "Baixa", "Média", "Alta", "Muito alta")
_FILETE = "#ECE7DD"
_SUAVE = f'style="color:{COR_SUAVE}"'
_ROTULO = (f"font-family:'{LETRA_TITULO}'; font-size:8.5pt; font-weight:700; color:#87938F; "
           "letter-spacing:1px; text-transform:uppercase")
_CABECA = f"font-family:'{LETRA_TITULO}'; font-weight:600; color:{COR_SUAVE}; text-align:left"


def _e(texto) -> str:
    return escape(str(texto))


def _secao(titulo: str) -> str:
    return (f"<p style=\"{_ROTULO}; margin-top:18px; margin-bottom:4px\">{_e(titulo)}</p>"
            f"<hr style='height:1px; background:#DFE5E1; border:none; margin:0'>")


CORES_NIVEL = ("#A93535", "#DC8B2F", "#78909C", "#8FC96B", "#27794D")


def _desmaiar(cor: str, opacidade: float = 0.23) -> str:
    """The design's faint segment (the colour at 23% over white), as a flat colour rich text can draw."""
    r, g, b = (int(cor[i:i + 2], 16) for i in (1, 3, 5))
    return "#" + "".join(f"{round(255 - (255 - c) * opacidade):02X}" for c in (r, g, b))


def banda(classe: str | None) -> str:
    """The five Fabres classes as a thin five-step track; the measured class is solid, the others stay faint."""
    if classe not in CLASSES:
        return f"<span {_SUAVE}>sem classe</span>"
    nivel = CLASSES.index(classe)
    celulas = "".join(f"<td bgcolor='{cor if i == nivel else _desmaiar(cor)}' width='20%' style='font-size:3pt'>&nbsp;</td>"
                      for i, cor in enumerate(CORES_NIVEL))
    return f"<table cellspacing='3' cellpadding='0' width='100%'><tr>{celulas}</tr></table>"


def _tabela_medicoes(titulo: str, medicoes) -> str:
    linhas = [f"<p style='font-weight:700; margin:10px 0 2px 0'>{_e(titulo)}</p>"
              "<table cellspacing='0' cellpadding='6' width='100%'>"]
    for m in medicoes:
        valor = "—" if m.valor is None else f"{m.valor:g} {m.unidade}".replace(".", ",").strip()
        classe = m.classe if m.valor is not None and m.classe in CLASSES else None
        cor = CORES_NIVEL[CLASSES.index(classe)] if classe else COR_SUAVE
        linhas.append(f"<tr><td width='9%' style='border-top:1px solid {_FILETE}'><b>{_e(m.nutriente)}</b></td>"
                      f"<td width='17%' nowrap style='border-top:1px solid {_FILETE}; color:{COR_SUAVE}'>"
                      f"{_e(valor).replace(' ', '&nbsp;')}</td>"
                      f"<td style='border-top:1px solid {_FILETE}'>{banda(classe)}</td>"
                      f"<td width='15%' align='right' nowrap style='border-top:1px solid {_FILETE}; color:{cor}; "
                      f"font-weight:700'>{_e(classe or 'sem classe').replace(' ', '&nbsp;')}</td></tr>")
    linhas.append("</table>")
    return "".join(linhas)


def _resultado(r: Relatorio) -> str:
    """The certificate's result line, worded as a hypothesis."""
    if r.hipoteses:
        texto = f"Hipótese para confirmação: carência de {', '.join(r.hipoteses)}"
    else:
        texto = "Sem hipótese de carência com os dados disponíveis"
    return (f"<table cellspacing='0' cellpadding='12' width='100%' style='margin-top:14px'><tr>"
            f"<td width='4' bgcolor='{VERDE}'></td><td bgcolor='#EDF5F0'>"
            f"<span style='font-size:8pt; font-weight:700; color:{VERDE_ESCURO}'>RESULTADO DA AVALIAÇÃO</span><br>"
            f"<span style=\"font-size:13.5pt; font-weight:700\">{_e(texto)}</span><br>"
            f"<span style='font-size:9pt; color:#8B4D22'>Esta conclusão é uma hipótese de trabalho, não um diagnóstico.</span>"
            f"</td></tr></table>")


def html_relatorio(r: Relatorio) -> str:
    t = r.talhao
    area = t.get("area_ha")
    identificacao = [("Talhão", t.get("cod_talhao") or "—"), ("Região", t.get("regiao") or "—"),
                     ("Área", f"{area:.1f} ha".replace(".", ",") if isinstance(area, (int, float)) else "—"),
                     ("Clone", t.get("clone") or "—"), ("Data da visita", r.data_visita.strftime("%d/%m/%Y")),
                     ("Técnico", r.tecnico or "não indicado")]
    grelha = "".join(f"<td style='border-right:1px solid {_FILETE}; padding:6px 10px'>"
                     f"<span style=\"{_CABECA}; font-size:9pt\">{_e(n)}</span><br><b>{_e(v)}</b></td>"
                     for n, v in identificacao)
    marca = (f"<table cellspacing='0' cellpadding='0' width='100%'><tr>"
             f"<td><span style='color:{VERDE}; font-size:13pt'>&#9679;</span>&nbsp;"
             f"<span style=\"font-family:'{LETRA_TITULO}'; font-size:12pt; font-weight:700\">EucaNutri</span><br>"
             f"<span {_SUAVE}>Apoio à decisão nutricional</span></td>"
             f"<td align='right'><b>Relatório de avaliação nutricional</b><br>"
             f"<span {_SUAVE}>{_e(r.titulo)}</span></td></tr></table>")
    carimbo = (f"<table cellspacing='0' cellpadding='5' style='margin:14px 0 12px 0; border:1.5px solid {FERRUGEM}'>"
               f"<tr><td><span style=\"font-family:'{LETRA_TITULO}'; font-weight:700; font-size:9pt; letter-spacing:2px; "
               f"color:{FERRUGEM}\">PARA CONFIRMAÇÃO NO TERRENO</span></td></tr></table>")
    partes = [f"<body style='background:{BRANCO}; color:{TINTA}'>", marca, carimbo,
              f"<table cellspacing='0' width='100%' style='border-top:1px solid #DFE5E1; "
              f"border-bottom:1px solid #DFE5E1'><tr>{grelha}</tr></table>",
              _resultado(r)]

    partes.append(_secao("Síntese por nutriente"))
    partes.append(f"<table cellspacing='0' cellpadding='6' width='100%'><tr><th style=\"{_CABECA}\" width='12%'>"
                  f"Nutriente</th><th style=\"{_CABECA}\" width='44%'>A favor</th><th style=\"{_CABECA}\">Contra</th></tr>")
    for ev in r.evidencias:
        favor = "<br>".join(map(_e, ev.a_favor)) or f"<span {_SUAVE}>—</span>"
        contra = "<br>".join(map(_e, ev.contra)) or f"<span {_SUAVE}>—</span>"
        partes.append(f"<tr><td style='border-top:1px solid {_FILETE}; font-family:\"{LETRA_TITULO}\"; "
                      f"font-size:14pt; font-weight:700'>{ev.nutriente}</td>"
                      f"<td style='border-top:1px solid {_FILETE}'>{favor}</td>"
                      f"<td style='border-top:1px solid {_FILETE}'>{contra}</td></tr>")
    partes.append("</table>")
    if r.hipotese_tecnico:
        partes.append(f"<p style='margin-top:8px'><b>Hipótese do técnico:</b> {_e(r.hipotese_tecnico)}</p>")

    partes.append(_secao("Resultados laboratoriais"))
    partes.append(_tabela_medicoes("Análise foliar", r.laboratorio.folha) if r.laboratorio.folha
                  else f"<p {_SUAVE}>Análise foliar: sem dados</p>")
    if r.laboratorio.solo:
        partes.append(_tabela_medicoes("Análise de solo", r.laboratorio.solo))

    partes.append(_secao("Chave dicotómica"))
    partes.append(f"<p>{_e(r.chave.resultado or '—') if r.chave.disponivel else _e(TEXTO_CHAVE_PENDENTE)}</p>")
    partes.append(_secao("Classificação da imagem"))
    if r.imagem:
        partes.append("<table cellspacing='0' cellpadding='4'>" + "".join(
            f"<tr><td width='160'>{_e(c)}</td><td align='right'><b>{p:.0%}</b></td></tr>"
            for c, p in sorted(r.imagem.items(), key=lambda x: -x[1])) + "</table>")
        partes.append(f"<p {_SUAVE}>Modelo experimental (85 fotografias de treino); não confirma uma carência.</p>")
    else:
        partes.append(f"<p {_SUAVE}>Sem fotografia classificada.</p>")
    partes.append(_secao(f"Contexto externo ({r.contexto_origem})"))
    if r.contexto:
        partes.append("<p>" + "<br>".join(f"<b>{_e(c.get('codigo'))}</b> {_e(c.get('condicao'))}: "
                                          f"{_e(str(c.get('estado')).replace('_', ' '))}" for c in r.contexto) + "</p>")
    else:
        partes.append(f"<p {_SUAVE}>dados insuficientes</p>")
    partes.append(_secao("Causas alternativas a descartar"))
    partes.append("<ul>" + "".join(f"<li>{_e(c)}</li>" for c in r.causas_alternativas) + "</ul>"
                  if r.causas_alternativas else f"<p {_SUAVE}>Nenhuma registada.</p>")
    # The stamp: the certificate's validation mark, saying what this document is and is not.
    partes.append(f"<p style='margin-top:22px; color:{FERRUGEM}; font-weight:700'>{_e(r.aviso_final)}</p>"
                  f"<hr style='height:1px; background:#DFE5E1; border:none'>"
                  f"<p align='center' {_SUAVE}>Relatório gerado pelo EucaNutri · Apoio à decisão técnica</p></body>")
    return "".join(partes)


class VistaRelatorio(QTextBrowser):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setStyleSheet(f"QTextBrowser {{ background: {BRANCO}; border: 1px solid #DFE5E1; border-radius: 7px;"
                           " padding: 22px 26px; }")

    def mostrar(self, relatorio: Relatorio | None) -> None:
        self.setHtml(html_relatorio(relatorio) if relatorio else f"<p {_SUAVE}>Escolha uma visita.</p>")
