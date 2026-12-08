"""PDF export of a Relatorio (A4, reportlab), set as an analysis certificate: ruled identification block,
lab values on their Fabres class bands, and the hypothesis stamp."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from eucanutri_app.relatorio.montar import TEXTO_CHAVE_PENDENTE, Relatorio
from eucanutri_app.ui.tema import CASTANHO, COR_SUAVE, ROXO, TINTA, TINTA_SEM_DADOS, TINTAS_CLASSE

CLASSES = ("Muito baixa", "Baixa", "Média", "Alta", "Muito alta")
_FONTES = Path(__file__).resolve().parent.parent / "ui" / "fontes"


def _registar_letras() -> tuple[str, str, str]:
    """Barlow for body, Barlow Condensed for titles and labels; Helvetica if the bundled files are missing."""
    try:
        for nome, ficheiro in (("Barlow", "Barlow-Regular.ttf"), ("Barlow-Bold", "Barlow-SemiBold.ttf"),
                               ("BarlowCond", "BarlowCondensed-Bold.ttf")):
            if nome not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont(nome, str(_FONTES / ficheiro)))
        return "Barlow", "Barlow-Bold", "BarlowCond"
    except Exception:
        return "Helvetica", "Helvetica-Bold", "Helvetica-Bold"


_LETRA, _NEGRITO, _CONDENSADA = _registar_letras()
_E = getSampleStyleSheet()
_CORPO = ParagraphStyle("corpo", parent=_E["Normal"], fontName=_LETRA, fontSize=9.5, leading=13,
                        textColor=colors.HexColor(TINTA))
_ROTULO = ParagraphStyle("rotulo", parent=_CORPO, fontName=_CONDENSADA, fontSize=9, textColor=colors.HexColor(TINTA))
_TITULO = ParagraphStyle("titulo", parent=_CORPO, fontName=_CONDENSADA, fontSize=22, leading=26, spaceAfter=6)
_SECAO = ParagraphStyle("secao", parent=_CORPO, fontName=_CONDENSADA, fontSize=11, leading=14,
                        textColor=colors.HexColor(TINTA), spaceBefore=12, spaceAfter=3)
_RESULTADO = ParagraphStyle("resultado", parent=_CORPO, fontName=_CONDENSADA, fontSize=14, leading=18, spaceBefore=8)
_AVISO = ParagraphStyle("aviso", parent=_CORPO, textColor=colors.HexColor(COR_SUAVE))
_CARIMBO = ParagraphStyle("carimbo", parent=_CORPO, fontName=_CONDENSADA, fontSize=12, textColor=colors.HexColor(ROXO))
_FILETE = colors.HexColor("#ECE7DD")
_LARGURA = 17 * cm


def _p(texto, estilo=_CORPO):
    return Paragraph(escape(str(texto)), estilo)


def _secao(titulo: str) -> list:
    linha = Table([[""]], colWidths=[_LARGURA], rowHeights=[1])
    linha.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1, colors.HexColor(TINTA))]))
    return [_p(titulo.upper(), _SECAO), linha]


def _tabela(linhas, larguras=None):
    tabela = Table(linhas, colWidths=larguras, hAlign="LEFT")
    tabela.setStyle(TableStyle([("FONT", (0, 0), (-1, 0), _CONDENSADA), ("FONT", (0, 1), (-1, -1), _LETRA),
                                ("FONTSIZE", (0, 0), (-1, -1), 9), ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor(COR_SUAVE)),
                                ("LINEBELOW", (0, 0), (-1, -2), 0.5, _FILETE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (0, -1), 0)]))
    return tabela


def _banda(classe: str | None):
    """The five Fabres classes as one band; the measured class is filled and named."""
    if classe not in CLASSES:
        return _p("sem classe", _AVISO)
    celulas = [[c if c == classe else "" for c in CLASSES]]
    banda = Table(celulas, colWidths=[1.85 * cm] * 5, rowHeights=[0.5 * cm])
    estilo = [("FONT", (0, 0), (-1, -1), _NEGRITO), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
              ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
              ("LINEAFTER", (0, 0), (-2, 0), 1.5, colors.white),
              ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(TINTA_SEM_DADOS[0]))]
    i = CLASSES.index(classe)
    fundo, texto = TINTAS_CLASSE[classe]
    estilo += [("BACKGROUND", (i, 0), (i, 0), colors.HexColor(fundo)), ("TEXTCOLOR", (i, 0), (i, 0), colors.HexColor(texto))]
    banda.setStyle(TableStyle(estilo))
    return banda


def _medicoes(titulo, medicoes):
    cabeca = Table([list(CLASSES)], colWidths=[1.85 * cm] * 5)
    cabeca.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), _CONDENSADA), ("FONTSIZE", (0, 0), (-1, -1), 7.5),
                                ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor(COR_SUAVE)),
                                ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0)]))
    linhas = [[titulo, "Resultado", cabeca]]
    for m in medicoes:
        valor = "—" if m.valor is None else f"{m.valor:g} {m.unidade}".replace(".", ",").strip()
        linhas.append([_p(m.nutriente, ParagraphStyle("n", parent=_CORPO, fontName=_NEGRITO)), valor, _banda(m.classe)])
    tabela = _tabela(linhas, [3 * cm, 3.4 * cm, 10.6 * cm])
    tabela.setStyle(TableStyle([("VALIGN", (0, 1), (-1, -1), "MIDDLE")]))
    return tabela


def _identificacao(r: Relatorio):
    t = r.talhao
    area = t.get("area_ha")
    campos = [("TALHÃO", t.get("cod_talhao") or "—"), ("REGIÃO", t.get("regiao") or "—"),
              ("ÁREA", f"{area:.1f} ha".replace(".", ",") if isinstance(area, (int, float)) else "—"),
              ("CLONE", t.get("clone") or "—"), ("DATA DA VISITA", r.data_visita.strftime("%d/%m/%Y")),
              ("TÉCNICO", r.tecnico or "não indicado")]
    rotulo = ParagraphStyle("r", parent=_CORPO, fontName=_CONDENSADA, fontSize=7.5, textColor=colors.HexColor(COR_SUAVE))
    valor = ParagraphStyle("v", parent=_CORPO, fontName=_NEGRITO)
    grelha = Table([[[_p(n, rotulo), _p(v, valor)] for n, v in campos]], colWidths=[_LARGURA / 6] * 6)
    grelha.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, 0), 1.5, colors.HexColor(TINTA)),
                                ("LINEBELOW", (0, 0), (-1, 0), 0.75, colors.HexColor(TINTA)),
                                ("LINEAFTER", (0, 0), (-2, 0), 0.5, _FILETE), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    return grelha


def _historia(r: Relatorio) -> list:
    resultado = (f"Hipótese para confirmação: carência de {', '.join(r.hipoteses)}" if r.hipoteses
                 else "Sem hipótese de carência com os dados disponíveis")
    s = [_p(r.titulo, _TITULO), _identificacao(r), _p(resultado, _RESULTADO), Spacer(1, 4)]

    s += _secao("Síntese por nutriente")
    nutriente = ParagraphStyle("nut", parent=_CORPO, fontName=_CONDENSADA, fontSize=13)
    linhas = [["Nutriente", "A favor", "Contra"]]
    linhas += [[_p(e.nutriente, nutriente), _p("; ".join(e.a_favor) or "—"), _p("; ".join(e.contra) or "—")]
               for e in r.evidencias]
    s.append(_tabela(linhas, [2.2 * cm, 7.4 * cm, 7.4 * cm]))
    if r.hipotese_tecnico:
        s += [Spacer(1, 4), _p(f"Hipótese do técnico: {r.hipotese_tecnico}")]

    s += _secao("Análise foliar")
    s.append(_medicoes("Folha", r.laboratorio.folha) if r.laboratorio.folha else _p("Folha: sem dados."))
    s += _secao("Análise de solo")
    s.append(_medicoes("Solo", r.laboratorio.solo) if r.laboratorio.solo else _p("Solo: sem dados."))

    s += _secao("Chave dicotómica")
    if r.chave.disponivel:
        s.append(_p(r.chave.resultado or "—"))
        if r.chave.fundamentacao:
            s.append(_p(r.chave.fundamentacao))
    else:
        s.append(_p(TEXTO_CHAVE_PENDENTE))

    s += _secao("Classificação da imagem")
    if r.imagem:
        linhas = [["Classe", "Probabilidade"]] + [[c, f"{p * 100:.0f}%"] for c, p in sorted(r.imagem.items(), key=lambda x: -x[1])]
        s.append(_tabela(linhas, [5 * cm, 3 * cm]))
        s.append(_p("Modelo experimental (85 fotografias de treino); não confirma uma carência.", _AVISO))
    else:
        s.append(_p("Sem fotografia classificada."))

    s += _secao(f"Contexto externo ({r.contexto_origem})")
    if r.contexto:
        linhas = [["Código", "Condição", "Estado"]]
        linhas += [[c.get("codigo"), c.get("condicao"), str(c.get("estado")).replace("_", " ")] for c in r.contexto]
        s.append(_tabela(linhas, [2.5 * cm, 6 * cm, 6 * cm]))
    else:
        s.append(_p("Contexto externo: dados insuficientes."))

    s += _secao("Causas alternativas a descartar")
    s += [_p(f"• {c}") for c in r.causas_alternativas] or [_p("Nenhuma registada.")]

    carimbo = Table([[[_p("PARA CONFIRMAÇÃO NO TERRENO", _CARIMBO),
                       _p(r.aviso_final, ParagraphStyle("c", parent=_CORPO, textColor=colors.HexColor(CASTANHO)))]]],
                    colWidths=[11 * cm], hAlign="LEFT")
    carimbo.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.5, colors.HexColor(ROXO)),
                                 ("LEFTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8),
                                 ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    s += [Spacer(1, 18), carimbo]
    return s


def exportar_pdf(relatorio: Relatorio, destino: Path) -> Path:
    destino = Path(destino)
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm, title=relatorio.titulo)
    doc.build(_historia(relatorio))
    return destino
