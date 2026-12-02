"""PDF export of a Relatorio (A4, reportlab)."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from eucanutri_app.relatorio.montar import TEXTO_CHAVE_PENDENTE, Relatorio
from eucanutri_app.ui.tema import CORES_CLASSE, VERDE

_E = getSampleStyleSheet()
_CORPO = ParagraphStyle("corpo", parent=_E["Normal"], fontSize=10, leading=14)
_TITULO = ParagraphStyle("titulo", parent=_E["Title"], textColor=colors.HexColor(VERDE), fontSize=17)
_SECAO = ParagraphStyle("secao", parent=_E["Heading2"], textColor=colors.HexColor(VERDE), fontSize=13, spaceBefore=10)
_AVISO = ParagraphStyle("aviso", parent=_CORPO, textColor=colors.HexColor("#6B7770"))


def _p(texto, estilo=_CORPO):
    return Paragraph(escape(str(texto)), estilo)


def _tabela(linhas, larguras=None, coluna_classe=None):
    tabela = Table(linhas, colWidths=larguras, hAlign="LEFT")
    estilo = [("FONT", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 9),
              ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.HexColor("#BBBBBB")),
              ("VALIGN", (0, 0), (-1, -1), "TOP")]
    if coluna_classe is not None:
        for i, linha in enumerate(linhas[1:], start=1):
            cor = CORES_CLASSE.get(linha[coluna_classe])
            if cor:
                estilo.append(("TEXTCOLOR", (coluna_classe, i), (coluna_classe, i), colors.HexColor(cor)))
    tabela.setStyle(TableStyle(estilo))
    return tabela


def _medicoes(titulo, medicoes):
    linhas = [[titulo, "Valor", "Unidade", "Classe", "Data"]]
    linhas += [[m.nutriente, "—" if m.valor is None else f"{m.valor:g}", m.unidade, m.classe or "sem dados", str(m.data or "—")]
               for m in medicoes]
    return _tabela(linhas, None, 3)


def _historia(r: Relatorio) -> list:
    s = [_p(r.titulo, _TITULO),
         _p(f"Região: {r.talhao.get('regiao') or '—'} · Clone: {r.talhao.get('clone') or '—'} · "
            f"Área: {r.talhao.get('area_ha') or '—'} ha"),
         _p(f"Data da visita: {r.data_visita} · Técnico: {r.tecnico or '—'}"), Spacer(1, 8)]

    s.append(_p("Síntese por nutriente", _SECAO))
    linhas = [["Nutriente", "A favor", "Contra"]]
    linhas += [[e.nutriente, _p("; ".join(e.a_favor) or "—"), _p("; ".join(e.contra) or "—")] for e in r.evidencias]
    s.append(_tabela(linhas, [2.2 * cm, 7.2 * cm, 7.2 * cm]))
    if r.hipotese_tecnico:
        s += [Spacer(1, 4), _p(f"Hipótese do técnico: {r.hipotese_tecnico}")]

    s.append(_p("Chave dicotómica", _SECAO))
    if r.chave.disponivel:
        s.append(_p(r.chave.resultado or "—"))
        if r.chave.fundamentacao:
            s.append(_p(r.chave.fundamentacao))
    else:
        s.append(_p(TEXTO_CHAVE_PENDENTE))

    s.append(_p("Classificação da imagem", _SECAO))
    if r.imagem:
        linhas = [["Classe", "Probabilidade"]] + [[c, f"{p * 100:.0f}%"] for c, p in sorted(r.imagem.items(), key=lambda x: -x[1])]
        s.append(_tabela(linhas, [5 * cm, 3 * cm]))
        s.append(_p("Modelo experimental (85 fotografias de treino); não confirma uma carência.", _AVISO))
    else:
        s.append(_p("Sem fotografia classificada."))

    s.append(_p("Histórico laboratorial (última análise)", _SECAO))
    s.append(_medicoes("Folha", r.laboratorio.folha))
    if r.laboratorio.solo:
        s += [Spacer(1, 6), _medicoes("Solo", r.laboratorio.solo)]
    else:
        s.append(_p("Solo: sem dados."))

    s.append(_p(f"Contexto externo ({r.contexto_origem})", _SECAO))
    if r.contexto:
        linhas = [["Código", "Condição", "Estado"]]
        linhas += [[c.get("codigo"), c.get("condicao"), str(c.get("estado")).replace("_", " ")] for c in r.contexto]
        s.append(_tabela(linhas, [2.5 * cm, 6 * cm, 6 * cm]))
    else:
        s.append(_p("Contexto externo: dados insuficientes."))

    s.append(_p("Causas alternativas a descartar", _SECAO))
    s += [_p(f"• {c}") for c in r.causas_alternativas] or [_p("Nenhuma registada.")]

    s += [Spacer(1, 14), _p(r.aviso_final, _AVISO)]
    return s


def exportar_pdf(relatorio: Relatorio, destino: Path) -> Path:
    destino = Path(destino)
    doc = SimpleDocTemplate(str(destino), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.8 * cm, bottomMargin=1.8 * cm, title=relatorio.titulo)
    doc.build(_historia(relatorio))
    return destino
