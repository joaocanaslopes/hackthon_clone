from eucanutri_app.ui.mapa import geojson_talhao
from tests.test_talhao import _poligono_hex


def test_geojson_em_wgs84():
    parcela = {"id_parcela": "p1", "cod_talhao": "T001", "geom": _poligono_hex(-8.0, 39.0)}
    fotos = [{"id_foto": "f1", "latitude": "39.005", "longitude": "-7.995"}, {"id_foto": "f2", "latitude": None, "longitude": None}]
    dados = geojson_talhao(parcela, fotos)
    assert dados["type"] == "FeatureCollection"
    poligono, *pontos = dados["features"]
    for lon, lat in poligono["geometry"]["coordinates"][0][0]:
        assert -9.6 < lon < -6.1 and 36.9 < lat < 42.2
    assert len(pontos) == 1
    assert pontos[0]["geometry"]["coordinates"] == [-7.995, 39.005]


def test_geojson_sem_geometria():
    assert geojson_talhao({"id_parcela": "p1"}, [])["features"] == []
