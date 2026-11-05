"""Write the database in two formats with the same tables:
- SQLite (DBeaver): primary and foreign keys, value checks.
- GeoPackage (QGIS): adds a point layer 'visitas' in ETRS89 / PT-TM06 (EPSG:3763).
"""
import os, sqlite3
import pandas as pd

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE observacoes (
    id          INTEGER PRIMARY KEY,   -- one plot visit in one year
    ano         INTEGER NOT NULL,
    regime      TEXT,
    regiao      TEXT,
    ciclo       INTEGER,
    rotacao     INTEGER,
    area_ha     REAL,
    idade_anos  REAL,
    acm         REAL,
    lcs         TEXT,
    latitude    REAL CHECK (latitude BETWEEN 36.9 AND 42.2),    -- mainland Portugal
    longitude   REAL CHECK (longitude BETWEEN -9.6 AND -6.1)
);
CREATE TABLE folha_long (
    id                INTEGER NOT NULL REFERENCES observacoes(id),
    ano               INTEGER NOT NULL,
    amostra           INTEGER NOT NULL,
    material_genetico TEXT,
    variavel          TEXT NOT NULL,
    valor             REAL,
    qualificador      TEXT CHECK (qualificador IN ('<', 'pendente', 'outlier')),
    valor_original    TEXT,
    unidade           TEXT,
    classe            TEXT,
    PRIMARY KEY (id, amostra, variavel)
);
CREATE TABLE solo_long (
    id             INTEGER NOT NULL REFERENCES observacoes(id),
    ano            INTEGER NOT NULL,
    amostra        INTEGER NOT NULL,
    variavel       TEXT NOT NULL,
    valor          REAL,
    qualificador   TEXT CHECK (qualificador IN ('<', 'pendente', 'outlier')),
    valor_original TEXT,
    unidade        TEXT,
    classe         TEXT,
    PRIMARY KEY (id, amostra, variavel)
);
CREATE TABLE diagnose_visual (
    id                       INTEGER NOT NULL REFERENCES observacoes(id),
    ano                      INTEGER NOT NULL,
    ficha                    INTEGER NOT NULL,
    regiao                   TEXT,
    material_genetico        TEXT,
    vitalidade_normal        TEXT CHECK (vitalidade_normal IN ('S', 'N')),
    abrangencia              TEXT CHECK (abrangencia IN ('G', 'P')),
    desordem_nao_nutricional TEXT CHECK (desordem_nao_nutricional IN ('CS', 'SS')),
    tipo_desordem            TEXT,
    desordem_nutricional     TEXT CHECK (desordem_nutricional IN ('CS', 'SS')),
    obs                      TEXT,
    PRIMARY KEY (id, ficha)
);
CREATE TABLE referencia_classes (
    tipo        TEXT NOT NULL,
    idade       TEXT NOT NULL,
    variavel    TEXT NOT NULL,
    classe      TEXT NOT NULL,
    ordem       INTEGER,
    minimo_incl REAL,
    maximo_excl REAL,
    unidade     TEXT,
    PRIMARY KEY (tipo, idade, variavel, classe)
);
"""


def _rows(df, cols):
    """Rows as tuples, NaN -> NULL."""
    out = df[cols].astype(object).where(df[cols].notna(), None)
    return [tuple(None if (isinstance(v, float) and pd.isna(v)) else v for v in r) for r in out.itertuples(index=False)]


def _fill(con, tables):
    for name, df in tables.items():
        cols = [r[1] for r in con.execute(f'PRAGMA table_info({name})')]
        cols = [c for c in cols if c in df.columns]
        con.executemany(f'INSERT INTO {name} ({", ".join(cols)}) VALUES ({", ".join("?" * len(cols))})', _rows(df, cols))


def write_sqlite(path, tables):
    """Create the database and return any foreign key errors."""
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    con.executescript(SCHEMA)
    _fill(con, tables)
    con.commit()
    errors = con.execute('PRAGMA foreign_key_check').fetchall()
    con.close()
    return errors


def write_geopackage(path, tables, epsg=3763):
    """EPSG:3763 = ETRS89 / PT-TM06 (mainland Portugal)."""
    import geopandas as gpd, pyogrio
    if os.path.exists(path):
        os.remove(path)
    visits = tables['observacoes'].copy()
    # lat/lon (WGS84) -> PT-TM06 metres
    g = gpd.GeoDataFrame(visits, geometry=gpd.points_from_xy(visits['longitude'], visits['latitude']), crs='EPSG:4326')
    g = g.to_crs(epsg=epsg)
    g['x_coord'] = g.geometry.x.round(1)
    g['y_coord'] = g.geometry.y.round(1)
    pyogrio.write_dataframe(g, path, layer='visitas', driver='GPKG', geometry_type='Point')
    for name, df in tables.items():
        if name == 'observacoes':
            continue
        df = df.copy()
        for c in df.columns:  # GPKG needs plain types
            if df[c].dtype == object:
                df[c] = df[c].map(lambda x: None if x is None or (isinstance(x, float) and pd.isna(x)) else str(x))
            if str(df[c].dtype) == 'Int64':
                df[c] = df[c].astype('float64')
        pyogrio.write_dataframe(df, path, layer=name, driver='GPKG')
