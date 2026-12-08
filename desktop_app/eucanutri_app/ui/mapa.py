"""Stand map: Leaflet (bundled) inside a QWebEngineView, fed with WGS84 GeoJSON."""
import json
from pathlib import Path

from pyproj import Transformer
import shapely
from shapely.geometry import mapping

from eucanutri_app.dominio.talhao import geometria

_PARA_WGS84 = Transformer.from_crs(3763, 4326, always_xy=True)


def _numero(valor) -> float | None:
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def geojson_talhao(parcela: dict, fotos: list[dict]) -> dict:
    elementos = []
    if parcela.get("geom"):
        forma = shapely.transform(geometria(parcela["geom"]), lambda x, y: _PARA_WGS84.transform(x, y), interleaved=False)
        elementos.append({"type": "Feature", "geometry": mapping(forma),
                          "properties": {"tipo": "parcela", "nome": parcela.get("cod_talhao") or parcela["id_parcela"]}})
    for foto in fotos:
        lat, lon = _numero(foto.get("latitude")), _numero(foto.get("longitude"))
        if lat is not None and lon is not None:
            elementos.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [lon, lat]},
                              "properties": {"tipo": "foto", "nome": foto.get("id_foto")}})
    # shapely returns tuples; JSON round-trip gives plain lists.
    return json.loads(json.dumps({"type": "FeatureCollection", "features": elementos}))


def html_mapa() -> str:
    """mapa.html with Leaflet's script and stylesheet inlined: the map engine will not load file:// sub-resources."""
    pasta = Path(__file__).parent
    html = (pasta / "mapa.html").read_text(encoding="utf-8")
    css = (pasta / "leaflet" / "leaflet.css").read_text(encoding="utf-8")
    js = (pasta / "leaflet" / "leaflet.js").read_text(encoding="utf-8").replace("//# sourceMappingURL=leaflet.js.map", "")
    html = html.replace('<link rel="stylesheet" href="leaflet/leaflet.css">', f"<style>{css}</style>")
    return html.replace('<script src="leaflet/leaflet.js"></script>', f"<script>{js}</script>")


class MapaTalhao:
    """Created lazily so screens and tests can run without QtWebEngine."""

    def __new__(cls, parent=None):
        from PySide6.QtCore import QUrl, Signal
        from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
        from PySide6.QtWebEngineWidgets import QWebEngineView

        class _Pagina(QWebEnginePage):
            escolhido = Signal(str)

            def javaScriptConsoleMessage(self, _nivel, mensagem, _linha, _fonte):
                if mensagem.startswith("abrir:"):
                    self.escolhido.emit(mensagem[len("abrir:"):])

        class _Vista(QWebEngineView):
            escolhido = Signal(str)

            def __init__(self):
                super().__init__(parent)
                pagina = _Pagina(self)
                pagina.escolhido.connect(self.escolhido)
                self.setPage(pagina)
                definicoes = self.settings()
                definicoes.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
                self._pronto = False
                self._pendente = None
                self.loadFinished.connect(self._carregado)
                # An https base URL lets the page fetch the satellite tiles.
                self.setHtml(html_mapa(), QUrl("https://eucanutri.local/"))

            def _carregado(self, _ok):
                self._pronto = True
                if self._pendente:
                    self.mostrar(*self._pendente)

            def mostrar(self, geojson: dict, online: bool) -> None:
                if not self._pronto:
                    self._pendente = (geojson, online)
                    return
                self.page().runJavaScript(f"mostrar({json.dumps(geojson)}, {str(online).lower()});")

        return _Vista()


def geojson_talhoes(talhoes: list[dict]) -> dict:
    """Several stands for the overview map: each dict has id_parcela, geom, nome and estado (the home page category)."""
    elementos = []
    for t in talhoes:
        if not t.get("geom"):
            continue
        try:
            forma = shapely.transform(geometria(t["geom"]), lambda x, y: _PARA_WGS84.transform(x, y), interleaved=False)
        except Exception:
            continue
        elementos.append({"type": "Feature", "geometry": mapping(forma),
                          "properties": {"tipo": "parcela", "id": t["id_parcela"], "nome": t.get("nome") or "",
                                         "estado": t.get("estado")}})
    return json.loads(json.dumps({"type": "FeatureCollection", "features": elementos}))
