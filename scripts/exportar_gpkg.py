"""Export the Supabase schema `eucanutri` to a GeoPackage.

Reads every table through the Data API (port 443, works on networks that block
the database ports) and writes one layer per table, with the same name, columns
and values. Geometry layers keep EPSG:3763.

Needs SUPABASE_URL and SUPABASE_SECRET_KEY in the .env at the project root, and the
schema `eucanutri` listed in Supabase > Project Settings > Data API > Exposed schemas.

Usage:
    python scripts/exportar_gpkg.py                  # -> Data/Data_out/eucanutri_supabase_<date>.gpkg
    python scripts/exportar_gpkg.py caminho.gpkg     # another output file
"""

import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT / '.env'
SCHEMA = 'eucanutri'
EPSG = 3763
PAGE = 1000

# Postgres type (as the Data API reports it) -> pandas dtype for the GeoPackage field.
DTYPES = {
    'smallint': 'Int64', 'integer': 'Int64', 'bigint': 'Int64', 'int16': 'Int64', 'int32': 'Int64',
    'int64': 'Int64',
    'real': 'float64', 'double precision': 'float64', 'numeric': 'float64',
    'boolean': 'boolean',
}
DATES = {'date'}
TIMESTAMPS = {'timestamp without time zone', 'timestamp with time zone'}


def api(path, extra_headers=None):
    headers = {'apikey': os.environ['SUPABASE_SECRET_KEY'], 'Accept-Profile': SCHEMA}
    headers.update(extra_headers or {})
    req = urllib.request.Request(os.environ['SUPABASE_URL'].rstrip('/') + '/rest/v1/' + path,
                                 headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors='replace')
        if 'PGRST106' in body:
            sys.exit(f'O schema {SCHEMA} não está exposto na API. No Supabase: Project Settings > '
                     f'Data API > Exposed schemas > acrescentar {SCHEMA}.')
        sys.exit(f'Erro {e.code} em {path.split("?")[0]}: {body[:300]}')


def table_columns():
    """{table: [(column, postgres type), ...]} in the table's column order."""
    spec = api('', {'Accept': 'application/openapi+json'})
    tables = {}
    for name, d in spec.get('definitions', {}).items():
        props = d.get('properties', {})
        tables[name] = [(c, p.get('format', '')) for c, p in props.items()]
    return tables


def fetch(table, order_col):
    rows, start = [], 0
    while True:
        page = api(f'{table}?select=*&order={order_col}.asc&limit={PAGE}&offset={start}')
        rows += page
        if len(page) < PAGE:
            return rows
        start += PAGE


def to_frame(rows, columns):
    names = [c for c, _ in columns]
    df = pd.DataFrame(rows, columns=names)
    geom_cols = [c for c, t in columns if t.startswith('extensions.geometry') or t.startswith('geometry')]
    for c, t in columns:
        if c in geom_cols:
            continue
        if t in DTYPES:
            df[c] = df[c].astype(DTYPES[t])
        elif t in DATES:
            df[c] = pd.to_datetime(df[c]).dt.date
        elif t in TIMESTAMPS:
            df[c] = pd.to_datetime(df[c], format='ISO8601')
        else:
            df[c] = df[c].astype(object).where(df[c].notna(), None)
    if not geom_cols:
        return df, None
    g = geom_cols[0]
    geoms = [None if v is None else shapely.from_geojson(json.dumps(v)) for v in df[g]]
    gdf = gpd.GeoDataFrame(df.drop(columns=[g]), geometry=gpd.GeoSeries(geoms, crs=EPSG))
    return gdf.rename_geometry(g), g


def main():
    if not load_dotenv(ENV):
        sys.exit(f'Ficheiro .env não encontrado em {ENV}')
    missing = [n for n in ('SUPABASE_URL', 'SUPABASE_SECRET_KEY') if not os.environ.get(n)]
    if missing:
        sys.exit(f'Falta preencher no .env: {", ".join(missing)}')

    out = Path(sys.argv[1]) if len(sys.argv) > 1 else \
        ROOT / 'Data' / 'Data_out' / f'eucanutri_supabase_{dt.date.today():%Y-%m-%d}.gpkg'
    if out.exists():
        sys.exit(f'{out} já existe. Apaga-o ou escolhe outro nome.')
    out.parent.mkdir(parents=True, exist_ok=True)

    tables = table_columns()
    if not tables:
        sys.exit(f'Não encontrei tabelas no schema {SCHEMA} (falta a permissão de leitura?).')

    for table in sorted(tables):
        columns = tables[table]
        rows = fetch(table, columns[0][0])
        frame, geom = to_frame(rows, columns)
        if geom:
            frame.to_file(out, layer=table, driver='GPKG', engine='pyogrio')
        else:
            gpd.GeoDataFrame(frame).to_file(out, layer=table, driver='GPKG', engine='pyogrio')
        print(f'{table:25s} {len(rows):5d}' + (f'  ({geom}, EPSG:{EPSG})' if geom else ''))

    print(f'\nGeoPackage escrito em {out}')


if __name__ == '__main__':
    main()
