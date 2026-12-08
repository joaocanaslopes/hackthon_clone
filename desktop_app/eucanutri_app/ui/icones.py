"""Thin line icons drawn with QPainter (the design uses Lucide-style outline icons; drawing them keeps the app free
of icon fonts and renders the same on every Windows version)."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap, QPolygonF


def _desenhar(cor: str, tamanho: int, funcao) -> QPixmap:
    pixmap = QPixmap(tamanho * 2, tamanho * 2)
    pixmap.fill(Qt.transparent)
    pixmap.setDevicePixelRatio(2)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(cor), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.scale(tamanho / 20, tamanho / 20)  # every icon is drawn on a 20x20 grid
    funcao(p)
    p.end()
    return pixmap


def _casa(p):
    p.drawPolyline(QPolygonF([QPointF(3, 9), QPointF(10, 3), QPointF(17, 9)]))
    p.drawPolyline(QPolygonF([QPointF(5, 8), QPointF(5, 17), QPointF(15, 17), QPointF(15, 8)]))
    p.drawRect(QRectF(8.5, 12, 3, 5))


def _mapa(p):
    p.drawPolygon(QPolygonF([QPointF(2.5, 5), QPointF(7.5, 3), QPointF(12.5, 5), QPointF(17.5, 3),
                             QPointF(17.5, 15), QPointF(12.5, 17), QPointF(7.5, 15), QPointF(2.5, 17)]))
    p.drawLine(QPointF(7.5, 3), QPointF(7.5, 15))
    p.drawLine(QPointF(12.5, 5), QPointF(12.5, 17))


def _camara(p):
    p.drawRoundedRect(QRectF(2.5, 6, 15, 10.5), 2, 2)
    p.drawPolyline(QPolygonF([QPointF(7, 6), QPointF(8.5, 3.5), QPointF(11.5, 3.5), QPointF(13, 6)]))
    p.drawEllipse(QPointF(10, 11), 3, 3)


def _documento(p):
    p.drawPolygon(QPolygonF([QPointF(5, 2.5), QPointF(12, 2.5), QPointF(15.5, 6), QPointF(15.5, 17.5),
                             QPointF(5, 17.5)]))
    p.drawPolyline(QPolygonF([QPointF(12, 2.5), QPointF(12, 6), QPointF(15.5, 6)]))
    p.drawLine(QPointF(7.5, 10), QPointF(13, 10))
    p.drawLine(QPointF(7.5, 13.5), QPointF(13, 13.5))


def _sincronizar(p):
    caminho = QPainterPath()
    caminho.arcMoveTo(QRectF(3.5, 3.5, 13, 13), 30)
    caminho.arcTo(QRectF(3.5, 3.5, 13, 13), 30, 150)
    p.drawPath(caminho)
    caminho = QPainterPath()
    caminho.arcMoveTo(QRectF(3.5, 3.5, 13, 13), 210)
    caminho.arcTo(QRectF(3.5, 3.5, 13, 13), 210, 150)
    p.drawPath(caminho)
    p.drawPolyline(QPolygonF([QPointF(15.5, 2.5), QPointF(16.2, 6.3), QPointF(12.5, 6.5)]))
    p.drawPolyline(QPolygonF([QPointF(4.5, 17.5), QPointF(3.8, 13.7), QPointF(7.5, 13.5)]))


def _folha(p):
    caminho = QPainterPath(QPointF(4, 16))
    caminho.cubicTo(QPointF(3, 8), QPointF(8, 3.5), QPointF(16.5, 3.5))
    caminho.cubicTo(QPointF(16.5, 12), QPointF(12, 17), QPointF(4, 16))
    p.drawPath(caminho)
    p.drawLine(QPointF(4, 16), QPointF(11, 9))


def _alerta(p):
    p.drawPolygon(QPolygonF([QPointF(10, 3), QPointF(18, 17), QPointF(2, 17)]))
    p.drawLine(QPointF(10, 8), QPointF(10, 12))
    p.drawPoint(QPointF(10, 14.5))


def _atividade(p):
    p.drawPolyline(QPolygonF([QPointF(2, 10), QPointF(6, 10), QPointF(8.5, 4), QPointF(11.5, 16),
                              QPointF(14, 10), QPointF(18, 10)]))


def _chevron(p):
    p.drawPolyline(QPolygonF([QPointF(8, 5), QPointF(13, 10), QPointF(8, 15)]))


def _seta(p):
    p.drawLine(QPointF(16, 10), QPointF(4, 10))
    p.drawPolyline(QPolygonF([QPointF(9, 5), QPointF(4, 10), QPointF(9, 15)]))


def _mais(p):
    p.drawLine(QPointF(10, 4), QPointF(10, 16))
    p.drawLine(QPointF(4, 10), QPointF(16, 10))


def _visto(p):
    p.drawPolyline(QPolygonF([QPointF(4, 10.5), QPointF(8, 14.5), QPointF(16, 5.5)]))


def _wifi(p):
    for r in (8.5, 5.5):
        caminho = QPainterPath()
        caixa = QRectF(10 - r, 15 - r, 2 * r, 2 * r)
        caminho.arcMoveTo(caixa, 45)
        caminho.arcTo(caixa, 45, 90)
        p.drawPath(caminho)
    p.drawPoint(QPointF(10, 15))


def _sem_rede(p):
    _wifi(p)
    p.drawLine(QPointF(3, 3), QPointF(17, 17))


def _sol(p):
    p.drawEllipse(QPointF(10, 10), 3.5, 3.5)
    import math
    for i in range(8):
        a = i * math.pi / 4
        p.drawLine(QPointF(10 + 6 * math.cos(a), 10 + 6 * math.sin(a)), QPointF(10 + 8 * math.cos(a), 10 + 8 * math.sin(a)))


def _floco(p):
    import math
    for i in range(3):
        a = i * math.pi / 3
        dx, dy = 7.5 * math.cos(a), 7.5 * math.sin(a)
        p.drawLine(QPointF(10 - dx, 10 - dy), QPointF(10 + dx, 10 + dy))


def _inseto(p):
    p.drawRoundedRect(QRectF(6.5, 6, 7, 11), 3.5, 3.5)
    p.drawLine(QPointF(10, 6), QPointF(10, 17))
    for y in (9, 12.5):
        p.drawLine(QPointF(6.5, y), QPointF(3, y - 1.5))
        p.drawLine(QPointF(13.5, y), QPointF(17, y - 1.5))
    p.drawLine(QPointF(8, 6), QPointF(7, 3))
    p.drawLine(QPointF(12, 6), QPointF(13, 3))


def _brilho(p):
    caminho = QPainterPath(QPointF(9, 3))
    caminho.quadTo(QPointF(9.5, 9.5), QPointF(15.5, 10))
    caminho.quadTo(QPointF(9.5, 10.5), QPointF(9, 17))
    caminho.quadTo(QPointF(8.5, 10.5), QPointF(2.5, 10))
    caminho.quadTo(QPointF(8.5, 9.5), QPointF(9, 3))
    p.drawPath(caminho)
    p.drawLine(QPointF(15.5, 2.5), QPointF(15.5, 6.5))
    p.drawLine(QPointF(13.5, 4.5), QPointF(17.5, 4.5))


def _carregar(p):
    p.drawPolyline(QPolygonF([QPointF(3, 13), QPointF(3, 17), QPointF(17, 17), QPointF(17, 13)]))
    p.drawLine(QPointF(10, 3), QPointF(10, 13))
    p.drawPolyline(QPolygonF([QPointF(6, 7), QPointF(10, 3), QPointF(14, 7)]))


def _descarregar(p):
    p.drawPolyline(QPolygonF([QPointF(3, 13), QPointF(3, 17), QPointF(17, 17), QPointF(17, 13)]))
    p.drawLine(QPointF(10, 3), QPointF(10, 13))
    p.drawPolyline(QPolygonF([QPointF(6, 9), QPointF(10, 13), QPointF(14, 9)]))


def _guardar(p):
    p.drawPolygon(QPolygonF([QPointF(3.5, 3.5), QPointF(13.5, 3.5), QPointF(16.5, 6.5), QPointF(16.5, 16.5),
                             QPointF(3.5, 16.5)]))
    p.drawRect(QRectF(6.5, 11, 7, 5.5))
    p.drawLine(QPointF(6.5, 3.5), QPointF(6.5, 7))


def _ajuda(p):
    p.drawEllipse(QPointF(10, 10), 7.5, 7.5)
    caminho = QPainterPath(QPointF(7.6, 8))
    caminho.cubicTo(QPointF(7.6, 5), QPointF(12.6, 5), QPointF(12.4, 8))
    caminho.cubicTo(QPointF(12.3, 9.8), QPointF(10, 10), QPointF(10, 12))
    p.drawPath(caminho)
    p.drawPoint(QPointF(10, 14.5))


def _estrela(p):
    import math
    pontos = []
    for i in range(10):
        r = 7.8 if i % 2 == 0 else 3.4
        a = -math.pi / 2 + i * math.pi / 5
        pontos.append(QPointF(10 + r * math.cos(a), 10.6 + r * math.sin(a)))
    p.drawPolygon(QPolygonF(pontos))


def _grafico(p):
    p.drawPolyline(QPolygonF([QPointF(3, 3), QPointF(3, 17), QPointF(17, 17)]))
    for x, y in ((7, 10), (11, 6), (15, 12)):
        p.drawLine(QPointF(x, 17), QPointF(x, y))


def _filtro(p):
    p.drawPolygon(QPolygonF([QPointF(3, 4), QPointF(17, 4), QPointF(11.5, 10.5), QPointF(11.5, 16), QPointF(8.5, 14.5),
                             QPointF(8.5, 10.5)]))


def _procurar(p):
    p.drawEllipse(QPointF(8.5, 8.5), 5, 5)
    p.drawLine(QPointF(12.2, 12.2), QPointF(16.5, 16.5))


def _definicoes(p):
    import math
    p.drawEllipse(QPointF(10, 10), 2.6, 2.6)
    pontos = []
    for i in range(16):
        r = 7.6 if i % 2 == 0 else 5.8
        a = i * math.pi / 8
        pontos.append(QPointF(10 + r * math.cos(a), 10 + r * math.sin(a)))
    p.drawPolygon(QPolygonF(pontos))


def _mais_horizontal(p):
    for x in (5, 10, 15):
        p.drawEllipse(QPointF(x, 10), 0.8, 0.8)


_FORMAS = {"casa": _casa, "mapa": _mapa, "camara": _camara, "documento": _documento,
           "sincronizar": _sincronizar, "folha": _folha, "alerta": _alerta, "atividade": _atividade,
           "chevron": _chevron, "seta": _seta, "mais": _mais, "visto": _visto, "wifi": _wifi, "sem_rede": _sem_rede,
           "sol": _sol, "floco": _floco, "inseto": _inseto, "brilho": _brilho, "carregar": _carregar,
           "descarregar": _descarregar, "guardar": _guardar, "ajuda": _ajuda, "estrela": _estrela,
           "grafico": _grafico, "filtro": _filtro, "definicoes": _definicoes, "mais_horizontal": _mais_horizontal,
           "procurar": _procurar}


def estrela_cheia(cor: str, tamanho: int = 18) -> QIcon:
    """A filled star (a starred stand)."""
    pixmap = QPixmap(tamanho * 2, tamanho * 2)
    pixmap.fill(Qt.transparent)
    pixmap.setDevicePixelRatio(2)
    p = QPainter(pixmap)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(cor), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QColor(cor))
    p.scale(tamanho / 20, tamanho / 20)
    _estrela(p)
    p.end()
    return QIcon(pixmap)


def icone(nome: str, cor: str, tamanho: int = 18) -> QIcon:
    return QIcon(_desenhar(cor, tamanho, _FORMAS[nome]))


def pixmap(nome: str, cor: str, tamanho: int = 18) -> QPixmap:
    return _desenhar(cor, tamanho, _FORMAS[nome])
