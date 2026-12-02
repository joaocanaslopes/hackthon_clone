"""What the app knows about one stand: latest analyses, deficiencies, history, context."""
import json
import unicodedata
from dataclasses import dataclass
from datetime import date
from functools import lru_cache

from pyproj import Transformer
from shapely import wkb
from shapely.geometry import Point, shape

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.sync.descarregar import contexto_em_cache

NUTRIENTES_FOLHA = {"N": ("n_pct", "n_classe", "%"), "P": ("p_pct", "p_classe", "%"),
                    "K": ("k_pct", "k_classe", "%"), "B": ("b_mg_kg", "b_classe", "mg/kg")}
NUTRIENTES_SOLO = {"pH": ("ph_h2o", "ph_h2o_classe", ""), "P": ("p_mg_kg", "p_classe", "mg/kg"),
                   "K": ("k_cmolc_kg", "k_classe", "cmolc/kg"), "B": ("b_mg_kg", "b_classe", "mg/kg")}
CLASSES_CARENCIA = ("Baixa", "Muito baixa")

_PARA_3763 = Transformer.from_crs(4326, 3763, always_xy=True)


@dataclass
class Medicao:
    nutriente: str
    valor: float | None
    classe: str | None
    unidade: str
    data: date | None


@dataclass
class ResumoTalhao:
    parcela: dict
    folha: list[Medicao]
    solo: list[Medicao]
    historico_folha: dict[str, list[Medicao]]
    carencias_folha: list[str]
    diagnoses: list[dict]
    fotos: list[dict]
    contexto: list[dict] | None
    visitas: list[dict]


def _data(texto) -> date | None:
    return date.fromisoformat(str(texto)[:10]) if texto else None


def _por_data(amostras: list[dict], campo: str) -> list[dict]:
    # Oldest first, undated samples at the end (they can't be placed in time).
    return sorted(amostras, key=lambda a: (_data(a.get(campo)) is None, _data(a.get(campo)) or date.min))


def _medicoes(amostra: dict | None, nutrientes: dict, campo_data: str) -> list[Medicao]:
    amostra = amostra or {}
    return [Medicao(n, amostra.get(v), amostra.get(c), u, _data(amostra.get(campo_data)))
            for n, (v, c, u) in nutrientes.items()]


def _mais_recente(ordenadas: list[dict], campo: str) -> dict | None:
    datadas = [a for a in ordenadas if a.get(campo)]
    return (datadas or ordenadas or [None])[-1]


def resumo_talhao(armazenamento: Armazenamento, id_parcela: str) -> ResumoTalhao:
    parcela = next(iter(armazenamento.linhas("parcelas_talhoes", id_parcela=id_parcela)), {"id_parcela": id_parcela})
    folhas = _por_data(armazenamento.linhas("analises_folhas", id_parcela=id_parcela), "dt_recolha")
    solos = _por_data(armazenamento.linhas("analises_solo", id_parcela=id_parcela), "dt_colheita")

    folha = _medicoes(_mais_recente(folhas, "dt_recolha"), NUTRIENTES_FOLHA, "dt_recolha")
    solo = _medicoes(_mais_recente(solos, "dt_colheita"), NUTRIENTES_SOLO, "dt_colheita") if solos else []
    historico = {n: [m for a in folhas for m in _medicoes(a, {n: NUTRIENTES_FOLHA[n]}, "dt_recolha")]
                 for n in NUTRIENTES_FOLHA}

    locais = [v for v in armazenamento.visitas() if v.get("id_parcela") == id_parcela]
    ids_locais = {v["id_visita_verif_carencia"] for v in locais}
    remotas = [v for v in armazenamento.linhas("visitas_verif_carencia", id_parcela=id_parcela)
               if v["id_visita_verif_carencia"] not in ids_locais]

    return ResumoTalhao(
        parcela=parcela, folha=folha, solo=solo, historico_folha=historico,
        carencias_folha=[m.nutriente for m in folha if m.classe in CLASSES_CARENCIA],
        diagnoses=armazenamento.linhas("diagnose_visual", id_parcela=id_parcela),
        fotos=armazenamento.linhas("fotografias", id_parcela=id_parcela),
        contexto=contexto_em_cache(armazenamento, id_parcela),
        visitas=remotas + locais,
    )


def folha_por_talhao(armazenamento: Armazenamento) -> dict[str, tuple[list[Medicao], list[str]]]:
    """Latest foliar analysis and deficient nutrients of every stand, reading the table once (for the home page)."""
    por_parcela: dict[str, list[dict]] = {}
    for amostra in armazenamento.linhas("analises_folhas"):
        por_parcela.setdefault(amostra.get("id_parcela"), []).append(amostra)
    resultado = {}
    for parcela in armazenamento.linhas("parcelas_talhoes"):
        folhas = _por_data(por_parcela.get(parcela["id_parcela"], []), "dt_recolha")
        folha = _medicoes(_mais_recente(folhas, "dt_recolha"), NUTRIENTES_FOLHA, "dt_recolha")
        resultado[parcela["id_parcela"]] = (folha, [m.nutriente for m in folha if m.classe in CLASSES_CARENCIA])
    return resultado


def _normalizar(texto) -> str:
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    return "".join(c for c in texto if not unicodedata.combining(c)).lower()


def procurar_talhoes(armazenamento: Armazenamento, texto: str) -> list[dict]:
    procura = _normalizar(texto).strip()
    parcelas = armazenamento.linhas("parcelas_talhoes")
    if not procura:
        return parcelas
    return [p for p in parcelas
            if any(procura in _normalizar(p.get(c)) for c in ("dcr_ext_14", "cod_talhao", "regiao"))]


@lru_cache(maxsize=512)
def _de_texto(texto: str):
    if texto.lstrip().startswith("{"):
        return shape(json.loads(texto))
    return wkb.loads(bytes.fromhex(texto))


def geometria(geom: dict | str):
    """Stand geometry in EPSG:3763. PostgREST returns GeoJSON objects; hex EWKB is also accepted."""
    return _de_texto(json.dumps(geom, sort_keys=True) if isinstance(geom, dict) else geom)


def talhao_mais_proximo(armazenamento: Armazenamento, lat: float, lon: float) -> dict | None:
    ponto = Point(*_PARA_3763.transform(lon, lat))
    parcelas = [p for p in armazenamento.linhas("parcelas_talhoes") if p.get("geom")]
    if not parcelas:
        return None
    return min(parcelas, key=lambda p: geometria(p["geom"]).distance(ponto))
