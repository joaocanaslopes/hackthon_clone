from shapely.geometry import MultiPolygon, Polygon
from shapely import wkb
from pyproj import Transformer

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.talhao import procurar_talhoes, resumo_talhao, talhao_mais_proximo

PARA_3763 = Transformer.from_crs(4326, 3763, always_xy=True)


def _poligono_hex(lon, lat, d=0.01):
    pontos = [PARA_3763.transform(x, y) for x, y in [(lon, lat), (lon + d, lat), (lon + d, lat + d), (lon, lat + d)]]
    return wkb.dumps(MultiPolygon([Polygon(pontos)]), hex=True, srid=3763)


def _poligono_geojson(lon, lat, d=0.01):
    """The format PostgREST returns for a PostGIS geometry column."""
    from shapely.geometry import mapping

    pontos = [PARA_3763.transform(x, y) for x, y in [(lon, lat), (lon + d, lat), (lon + d, lat + d), (lon, lat + d)]]
    geojson = mapping(MultiPolygon([Polygon(pontos)]))
    return {"type": geojson["type"], "crs": {"type": "name", "properties": {"name": "EPSG:3763"}},
            "coordinates": [[[list(p) for p in anel] for anel in poligono] for poligono in geojson["coordinates"]]}


def _arm(tmp_path):
    arm = Armazenamento(tmp_path / "t.db")
    arm.substituir_tabela("parcelas_talhoes", [
        {"id_parcela": "p1", "dcr_ext_14": "ÁGUA DE PRATA", "cod_talhao": "T001_EG", "regiao": "Vale do Tejo", "geom": _poligono_hex(-8.0, 39.0)},
        {"id_parcela": "p2", "dcr_ext_14": "CAFEDE", "cod_talhao": "T038_EG", "regiao": "Interior", "geom": _poligono_geojson(-7.5, 39.8)},
    ], "id_parcela")
    arm.substituir_tabela("analises_folhas", [
        {"id_amostra_folha": 1, "id_parcela": "p1", "dt_recolha": "2022-05-01", "n_pct": 1.6, "n_classe": "Média", "p_pct": 0.06, "p_classe": "Muito baixa", "k_pct": 0.5, "k_classe": "Baixa", "b_mg_kg": 20, "b_classe": "Média"},
        {"id_amostra_folha": 2, "id_parcela": "p1", "dt_recolha": "2024-05-01", "n_pct": 0.7, "n_classe": "Baixa", "p_pct": 0.12, "p_classe": "Média", "k_pct": 0.7, "k_classe": "Média", "b_mg_kg": 9, "b_classe": "Muito baixa"},
        {"id_amostra_folha": 3, "id_parcela": "p1", "dt_recolha": None, "n_pct": 3.0, "n_classe": "Alta"},
    ], "id_amostra_folha")
    return arm


def test_resumo_usa_amostra_mais_recente(tmp_path):
    resumo = resumo_talhao(_arm(tmp_path), "p1")
    n = next(m for m in resumo.folha if m.nutriente == "N")
    assert n.valor == 0.7 and n.classe == "Baixa" and str(n.data) == "2024-05-01"
    assert [m.valor for m in resumo.historico_folha["N"]][:2] == [1.6, 0.7]


def test_carencias_folha_baixa_e_muito_baixa(tmp_path):
    assert resumo_talhao(_arm(tmp_path), "p1").carencias_folha == ["N", "B"]


def test_resumo_talhao_sem_analises(tmp_path):
    resumo = resumo_talhao(_arm(tmp_path), "p2")
    assert resumo.solo == [] and resumo.carencias_folha == [] and resumo.contexto is None
    assert all(m.valor is None for m in resumo.folha)


def test_procurar_ignora_acentos(tmp_path):
    assert [p["id_parcela"] for p in procurar_talhoes(_arm(tmp_path), "agua")] == ["p1"]
    assert len(procurar_talhoes(_arm(tmp_path), "")) == 2


def test_talhao_mais_proximo_dentro_do_poligono(tmp_path):
    arm = _arm(tmp_path)
    assert talhao_mais_proximo(arm, 39.805, -7.495)["id_parcela"] == "p2"
    assert talhao_mais_proximo(arm, 38.9, -8.1)["id_parcela"] == "p1"


def test_folha_de_todos_os_talhoes_igual_ao_resumo(tmp_path):
    from eucanutri_app.dominio.talhao import folha_por_talhao

    arm = _arm(tmp_path)
    todas = folha_por_talhao(arm)
    for id_parcela in ("p1", "p2"):
        resumo = resumo_talhao(arm, id_parcela)
        assert todas[id_parcela] == (resumo.folha, resumo.carencias_folha)
