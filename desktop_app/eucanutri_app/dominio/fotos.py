"""New visits and photo import (copy into the app folder, read EXIF GPS, build the fotos_visitas row)."""
import shutil
import uuid
from datetime import datetime
from pathlib import Path

from PIL import Image, UnidentifiedImageError
from pyproj import Transformer

from eucanutri_app.classificador.modelo import FormatoNaoSuportado

_PARA_3763 = Transformer.from_crs(4326, 3763, always_xy=True)
GPS_IFD, EXIF_IFD = 0x8825, 0x8769


def nova_visita(id_parcela: str, parcela: dict, tecnico: str) -> dict:
    idade = parcela.get("idade")
    return {
        "id_visita_verif_carencia": f"visita_carencia_{{{uuid.uuid4()}}}",
        "id_parcela": id_parcela,
        "dt_visita": datetime.now().replace(microsecond=0).isoformat(),
        "responsavel_registo": tecnico,
        "clone": parcela.get("clone"),
        "idade": None if idade is None else f"{idade:g}",
        "chave_versao": None,
    }


def _graus(valores, referencia) -> float | None:
    try:
        g, m, s = (float(v) for v in valores)
    except (TypeError, ValueError):
        return None
    decimal = g + m / 60 + s / 3600
    return -decimal if referencia in ("S", "W") else decimal


def _texto(numero: float | None) -> str | None:
    return None if numero is None else f"{numero:.6f}".rstrip("0").rstrip(".")


def _exif(ficheiro: Path) -> tuple[dict, dict, dict]:
    try:
        with Image.open(ficheiro) as imagem:
            exif = imagem.getexif()
            return dict(exif), dict(exif.get_ifd(GPS_IFD)), dict(exif.get_ifd(EXIF_IFD))
    except (UnidentifiedImageError, OSError):
        return {}, {}, {}


def _float(valor) -> float | None:
    try:
        return float(valor)
    except (TypeError, ValueError):
        return None


def importar_foto(ficheiro: Path, id_visita: str, pasta_fotos: Path) -> tuple[dict, Path]:
    ficheiro = Path(ficheiro)
    try:
        with Image.open(ficheiro) as imagem:
            imagem.verify()
    except (UnidentifiedImageError, OSError) as erro:
        raise FormatoNaoSuportado(f"{ficheiro.name}: formato de imagem não suportado (use JPG ou PNG)") from erro
    id_foto = f"foto_visita_{{{uuid.uuid4()}}}"
    pasta_fotos.mkdir(parents=True, exist_ok=True)
    destino = pasta_fotos / f"{id_foto}{ficheiro.suffix.lower()}"
    shutil.copy2(ficheiro, destino)

    base, gps, extra = _exif(destino)
    lat, lon = _graus(gps.get(2), gps.get(1)), _graus(gps.get(4), gps.get(3))
    geom = None
    if lat is not None and lon is not None:
        x, y = _PARA_3763.transform(lon, lat)
        geom = f"SRID=3763;POINT({x:.2f} {y:.2f})"
    momento = extra.get(0x9003) or base.get(306)
    try:
        momento = datetime.strptime(str(momento), "%Y:%m:%d %H:%M:%S").isoformat() if momento else None
    except ValueError:
        momento = None

    foto = {
        "id_foto": id_foto,
        "id_visita_verif_carencia": id_visita,
        "geom": geom,
        "filename": ficheiro.name,
        "latitude": _texto(lat),
        "longitude": _texto(lon),
        "altitude": _float(gps.get(6)),
        "direction": _float(gps.get(17)),
        "timestamp": momento,
    }
    return foto, destino
