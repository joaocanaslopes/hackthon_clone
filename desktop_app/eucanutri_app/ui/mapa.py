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


class MapaTalhao:
    """Created lazily so screens and tests can run without QtWebEngine."""

    def __new__(cls, parent=None):
        from PySide6.QtCore import QUrl
        from PySide6.QtWebEngineCore import QWebEngineSettings
        from PySide6.QtWebEngineWidgets import QWebEngineView

        class _Vista(QWebEngineView):
            def __init__(self):
                super().__init__(parent)
                definicoes = self.settings()
                definicoes.setAttribute(QWebEngineSettings.LocalContentCanAccessRemoteUrls, True)
                self._pronto = False
                self._pendente = None
                self.loadFinished.connect(self._carregado)
                self.setUrl(QUrl.fromLocalFile(str(Path(__file__).with_name("mapa.html"))))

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
