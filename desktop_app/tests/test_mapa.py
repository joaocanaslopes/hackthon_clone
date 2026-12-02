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


def test_geometria_em_geojson_como_vem_do_supabase():
    # PostgREST serialises PostGIS geometries as GeoJSON objects (with a crs member), not hex EWKB.
    from tests.test_talhao import _poligono_geojson

    parcela = {"id_parcela": "p1", "cod_talhao": "T001", "geom": _poligono_geojson(-8.0, 39.0)}
    poligono = geojson_talhao(parcela, [])["features"][0]
    for lon, lat in poligono["geometry"]["coordinates"][0][0]:
        assert -8.01 < lon < -7.98 and 38.99 < lat < 39.02


def test_pagina_do_mapa_leva_o_leaflet_embutido():
    # The map engine refuses to load file:// scripts, so Leaflet must travel inside the page.
    from eucanutri_app.ui.mapa import html_mapa

    html = html_mapa()
    assert 'src="leaflet/leaflet.js"' not in html and 'href="leaflet/leaflet.css"' not in html
    assert 't.version="1.9.4"' in html and ".leaflet-container" in html
    assert "function mostrar(dados, online)" in html
