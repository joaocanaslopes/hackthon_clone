"""Which stands the home page shows: assigned by the company, starred by the technician, or all of them."""
import json
from dataclasses import dataclass, field

from pyproj import Transformer
from shapely.geometry import Point

from eucanutri_app.dados.armazenamento import Armazenamento
from eucanutri_app.dominio.talhao import geometria

_PARA_3763 = Transformer.from_crs(4326, 3763, always_xy=True)
CHAVE_FAVORITOS = "favoritos"


@dataclass
class TalhoesInicio:
    talhoes: list[dict]
    todos: bool  # True when the technician has nothing assigned or starred: every stand is shown
    atribuidos: set[str] = field(default_factory=set)
    marcados: set[str] = field(default_factory=set)


def favoritos(armazenamento: Armazenamento) -> set[str]:
    return set(json.loads(armazenamento.meta(CHAVE_FAVORITOS) or "[]"))


def alternar_favorito(armazenamento: Armazenamento, id_parcela: str) -> bool:
    marcados = favoritos(armazenamento)
    agora = id_parcela not in marcados
    marcados = marcados | {id_parcela} if agora else marcados - {id_parcela}
    armazenamento.definir_meta(CHAVE_FAVORITOS, json.dumps(sorted(marcados)))
    return agora


def talhoes_do_tecnico(armazenamento: Armazenamento) -> TalhoesInicio:
    parcelas = {p["id_parcela"]: p for p in armazenamento.linhas("parcelas_talhoes")}
    atribuidos = [l["id_parcela"] for l in armazenamento.linhas("tecnicos_talhoes") if l["id_parcela"] in parcelas]
    marcados = favoritos(armazenamento) & parcelas.keys()
    ordem = list(dict.fromkeys(atribuidos + sorted(marcados, key=lambda i: str(parcelas[i].get("dcr_ext_14")))))
    if not ordem:
        todos = sorted(parcelas.values(), key=lambda p: (str(p.get("dcr_ext_14")), str(p.get("cod_talhao"))))
        return TalhoesInicio(todos, True)
    return TalhoesInicio([parcelas[i] for i in ordem], False, set(atribuidos), marcados)


def talhao_onde_estou(armazenamento: Armazenamento, lat: float, lon: float) -> dict | None:
    ponto = Point(*_PARA_3763.transform(lon, lat))
    return next((p for p in armazenamento.linhas("parcelas_talhoes")
                 if p.get("geom") and geometria(p["geom"]).contains(ponto)), None)
