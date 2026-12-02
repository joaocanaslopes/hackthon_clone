"""On-screen rendering of a Relatorio."""
from html import escape

from PySide6.QtWidgets import QTextBrowser

from eucanutri_app.relatorio.montar import TEXTO_CHAVE_PENDENTE, Relatorio
from eucanutri_app.ui.cartoes import chip_classe

_SUAVE = 'style="color:#6B7770"'


def html_relatorio(r: Relatorio) -> str:
    e = lambda t: escape(str(t))  # noqa: E731
    partes = [f"<h2 style='color:#2E6B3F'>{e(r.titulo)}</h2>",
              f"<p {_SUAVE}>Data da visita: {r.data_visita} · Técnico: {e(r.tecnico or '—')}</p>",
              "<h3>Síntese por nutriente</h3><table cellpadding='4' width='100%'>"
              "<tr><th align='left'>Nutriente</th><th align='left'>A favor</th><th align='left'>Contra</th></tr>"]
    for ev in r.evidencias:
        partes.append(f"<tr><td><b>{ev.nutriente}</b></td><td>{'<br>'.join(map(e, ev.a_favor)) or '—'}</td>"
                      f"<td>{'<br>'.join(map(e, ev.contra)) or '—'}</td></tr>")
    partes.append("</table>")
    if r.hipotese_tecnico:
        partes.append(f"<p><b>Hipótese do técnico:</b> {e(r.hipotese_tecnico)}</p>")
    partes.append("<h3>Chave dicotómica</h3>")
    partes.append(f"<p>{e(r.chave.resultado or '—') if r.chave.disponivel else e(TEXTO_CHAVE_PENDENTE)}</p>")
    partes.append("<h3>Classificação da imagem</h3>")
    if r.imagem:
        partes.append("<p>" + " · ".join(f"{e(c)} {p:.0%}" for c, p in sorted(r.imagem.items(), key=lambda x: -x[1])) + "</p>")
    else:
        partes.append(f"<p {_SUAVE}>Sem fotografia classificada.</p>")
    partes.append("<h3>Última análise foliar</h3><p>")
    partes.append("<br>".join(f"<b>{m.nutriente}</b> {'' if m.valor is None else f'{m.valor:g} {m.unidade}'} · {chip_classe(m.classe)}"
                              for m in r.laboratorio.folha) or "sem dados")
    partes.append(f"</p><h3>Contexto externo <span {_SUAVE}>({e(r.contexto_origem)})</span></h3>")
    if r.contexto:
        partes.append("<p>" + "<br>".join(f"<b>{e(c.get('codigo'))}</b> {e(c.get('condicao'))}: "
                                          f"{e(str(c.get('estado')).replace('_', ' '))}" for c in r.contexto) + "</p>")
    else:
        partes.append(f"<p {_SUAVE}>dados insuficientes</p>")
    partes.append("<h3>Causas alternativas a descartar</h3>")
    partes.append("<ul>" + "".join(f"<li>{e(c)}</li>" for c in r.causas_alternativas) + "</ul>"
                  if r.causas_alternativas else f"<p {_SUAVE}>Nenhuma registada.</p>")
    partes.append(f"<p {_SUAVE}><i>{e(r.aviso_final)}</i></p>")
    return "".join(partes)


class VistaRelatorio(QTextBrowser):
    def mostrar(self, relatorio: Relatorio | None) -> None:
        self.setHtml(html_relatorio(relatorio) if relatorio else f"<p {_SUAVE}>Escolha uma visita.</p>")
