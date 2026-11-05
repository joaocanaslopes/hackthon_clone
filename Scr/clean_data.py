"""Clean the RAIZ eucalyptus nutrition Excel file and build the project outputs.

Usage:
    python src/clean_data.py <raiz_file.xlsx> [output_dir]

Outputs (in output_dir, default "saida"):
    eucanutri_visualizacao.xlsx  - tables for reading
    eucanutri.sqlite             - database (DBeaver)
    eucanutri.gpkg               - database (QGIS)

Table and column names are kept in Portuguese to match the source data.
"""
import os
import re
import sys

import openpyxl
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from data_dictionary import add_readme
from database import write_geopackage, write_sqlite
from excel_format import format_workbook
from quality_checks import colour_checks, run_checks
from reference_classes import leaf_class, reference_table, soil_class

# Block titles in each yearly sheet (T2019 ... T2025)
BLOCKS = {'Soil': 'solo', 'Leaf analysis': 'folha', 'Visual diagnosis': 'visual'}

LEAF_UNITS = {**{v: '%' for v in ['N', 'C', 'P', 'K', 'Ca', 'Mg', 'S']},
              **{v: 'mg/kg' for v in ['B', 'Cu', 'Zn', 'Fe', 'Mn']}}
SOIL_UNITS = {'ph_h2o': 'pH', 'ce_dsm': 'dS/m', 'mo_pct': '%', 'N': '%', 'P': 'mg/kg',
              'K': 'cmolc/kg', 'Ca': 'cmolc/kg', 'Mg': 'cmolc/kg', 'Na': 'cmolc/kg', 'gsb_pct': '%',
              'B': 'mg/kg', 'Cu': 'mg/kg', 'Zn': 'mg/kg', 'Fe': 'mg/kg', 'Mn': 'mg/kg', 'terra_fina_pct': '%'}
LEAF_VARS = ['N', 'P', 'K', 'Ca', 'Mg', 'S', 'C', 'B', 'Cu', 'Zn', 'Fe', 'Mn']
SOIL_VARS = list(SOIL_UNITS)
NUTRIENTS = ['K', 'Ca', 'Mg', 'Na', 'B', 'Cu', 'Zn', 'Fe', 'Mn', 'N', 'P', 'S', 'C']

# Font colours RAIZ uses to mark the Fabres class of each value
RAIZ_COLOURS = {'FF006600': 'Média', 'FF92D050': 'Média', 'FF00B050': 'Média', 'FF0C3612': 'Média', 'FF4F6228': 'Média',
                'FFFFC000': 'Baixa', 'FFE36C0A': 'Baixa', 'FFE26B0A': 'Baixa',
                'FFFF0000': 'Muito baixa', 'FFC00000': 'Muito baixa', 'FFC0504D': 'Muito baixa'}
EXPECTED_COLOUR = {'Muito baixa': 'Muito baixa', 'Baixa': 'Baixa', 'Média': 'Média', 'Alta': 'sem cor', 'Muito alta': 'sem cor'}

FIRST_COLUMNS = ['ano', 'id', 'regiao', 'regime', 'idade_anos']


# Reading

def column_name(parts, block):
    """Map a source header (1-3 rows, possibly merged) to a standard column name."""
    top, *subs = [str(p).strip() for p in parts if p is not None and str(p).strip()]
    sub = subs[0] if subs else ''
    t = top.lower()
    if block == 'visual':
        everything = ' '.join([top] + subs).lower()
        if 'field observation' in everything: return 'obs'
        if 'disorder type' in everything: return 'tipo_desordem'
        if t.startswith('non-nutritional'): return 'desordem_nao_nutricional'
        if t.startswith('nutritional'): return 'desordem_nutricional'
        if t.startswith('normal vitality'): return 'vitalidade_normal'
        if t.startswith('symptom extent'): return 'abrangencia'
    if t == 'id_hackathon': return 'id'
    if t.startswith('management regime'): return 'regime'
    if t == 'region': return 'regiao'
    if 'management' in t and 'name' in t or t.startswith('mu code'): return 'ug_nome'
    if 'management' in t and 'code' in t: return 'ug_codigo'
    if t == 'plot': return 'parcela'
    if t == 'dominant lcs': return 'lcs'
    if t.startswith('depth') or t.startswith('sampling depth'): return 'profundidade'
    if t == 'hz': return 'zona_homogenea'
    if t.startswith('% fine'): return 'terra_fina_pct'
    if t == 'texture': return 'textura'
    if t == 'genetic material': return 'material_genetico'
    if t.startswith('phh2o'): return 'ph_h2o'
    if t.startswith('ec'): return 'ce_dsm'
    if t.startswith('om'): return 'mo_pct'
    if t.startswith('exchange complex') or t.startswith('micronutrients'):
        name = sub.split('(')[0].strip()
        return 'gsb_pct' if name.upper().startswith('GSB') else name
    base = re.sub(r'\(.*?\)', '', top).strip()
    return base if base in NUTRIENTS else None


def read_year_sheets(path):
    """Read the soil, leaf and visual blocks of every T20xx sheet. One dict per data row."""
    wb = openpyxl.load_workbook(path)
    rows = {b: [] for b in BLOCKS.values()}
    notes = []  # rows without id inside a block
    for ws in wb.worksheets:
        if not re.match(r'T20\d\d$', ws.title):
            continue
        year = int(ws.title[1:])
        block = header = names = last = None
        for row in ws.iter_rows():
            values = [c.value for c in row]
            first = values[0].strip() if isinstance(values[0], str) else values[0]
            if first in BLOCKS:
                block, header, names, last = BLOCKS[first], None, None, None
                continue
            if block is None:
                continue
            if first == 'ID_Hackathon':
                header, names = [[v] for v in values], None
                continue
            if header is not None and names is None and first is None:  # extra header rows
                for i, v in enumerate(values):
                    if v is not None:
                        header[i].append(v)
                continue
            if isinstance(first, (int, float)) and header is not None:
                if names is None:  # merged header cells: carry the group name to the right
                    names, group = [], None
                    for parts in header:
                        if parts[0] is not None:
                            group = parts[0]
                        elif len(parts) > 1 and group is not None:
                            parts = [group] + parts[1:]
                        names.append(column_name(parts, block) if any(p is not None for p in parts) else None)
                rec = {'ano': year, 'origem': f'{ws.title}!{row[0].row}', '_cor': {}}
                for name, cell in zip(names, row):
                    v = cell.value
                    if name and v is not None and not (isinstance(v, str) and not v.strip()):
                        rec[name] = v.strip() if isinstance(v, str) else v
                        colour = cell.font.color if cell.font else None
                        rec['_cor'][name] = colour.rgb if colour is not None and colour.type == 'rgb' else 'tema'
                rec['id'] = int(rec['id'])
                rows[block].append(rec)
                last = rec
                continue
            text = [str(v).strip() for v in values if v is not None and str(v).strip()]
            if text and names is not None:
                if block == 'visual' and last is not None:  # continuation of the previous field notes
                    last['obs'] = (str(last.get('obs', '')) + ' ' + ' '.join(text)).strip()
                    notes.append((ws.title, row[0].row, 'nota sem id juntada às obs da linha anterior', ' '.join(text)))
                else:
                    notes.append((ws.title, row[0].row, f'nota no bloco {block}', ' '.join(text)))
    return rows, notes


# Value helpers

def parse_value(v):
    """Return (number, qualifier). '< 0.04' -> (0.04, '<'), 's/r' -> (None, 'pendente'), '129.8*' -> (129.8, 'outlier')."""
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return None, None
    if isinstance(v, (int, float)):
        return float(v), None
    t = str(v).strip().replace(',', '.')
    if t.lower() == 's/r':
        return None, 'pendente'
    if t.endswith('*'):
        try:
            return float(t.rstrip('*').strip()), 'outlier'
        except ValueError:
            pass
    m = re.match(r'^([<>])\s*([\d.]+)$', t)
    if m:
        return float(m.group(2)), m.group(1)
    try:
        return float(t), None
    except ValueError:
        return None, 'texto'


def display_value(v):
    """Value for the wide (reading) tables: a number, or a standard text such as '< 0.04' or 's/r'."""
    num, q = parse_value(v)
    if q == '<': return f'< {num:g}'
    if q == 'pendente': return 's/r'
    if q == 'outlier': return f'{num:g}*'
    if q == 'texto': return str(v)
    return num


COORD = re.compile(r'^(\d+)°(\d+)[′\'](\d+(?:[.,]\d*)?)?[″"]?([NSEWO])?$')


def parse_coordinate(v):
    """'40°7′31,38' or 39°40'04.8" -> decimal degrees. Returns (value, hemisphere letter or None)."""
    if v is None or pd.isna(v):
        return None, None
    m = COORD.match(re.sub(r'\s+', '', str(v).replace('\xa0', '')))
    if not m:
        return None, None
    deg, mins, secs, hemi = m.groups()
    return int(deg) + int(mins) / 60 + float((secs or '0').replace(',', '.')) / 3600, hemi


def normalise_zone(v):
    """'6/7', '6 e 8 ', 6.0 -> '6 e 7', '6 e 8', '6'. '-' -> None."""
    if v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() in ('', '-', 'nan'):
        return None
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    parts = re.split(r'\s*(?:e|/|,)\s*', str(v).strip())
    return ' e '.join(p for p in parts if p)


def to_long(df, variables, units, keys):
    """One row per measured value."""
    out = []
    for _, r in df.iterrows():
        for var in variables:
            if var in df and pd.notna(r[var]):
                num, q = parse_value(r[var])
                out.append({**{k: r[k] for k in keys}, 'variavel': var, 'valor': num, 'qualificador': q,
                            'valor_original': str(r[var]).strip(), 'unidade': units[var],
                            'origem': r['origem'], '_cor': r['_cor'].get(var)})
    return pd.DataFrame(out)


def add_class_columns(wide, long, variables):
    p = long[long['variavel'].isin(variables)].pivot_table(index=['id', 'amostra'], columns='variavel',
                                                           values='classe', aggfunc='first')
    p.columns = [f'classe_{c}' for c in p.columns]
    return wide.merge(p.reset_index(), on=['id', 'amostra'], how='left')


def order_columns(df, last=('origem',)):
    """Context columns first, drop always-empty columns, sort by year and id."""
    cols = [c for c in df.columns if df[c].notna().any()]
    middle = [c for c in cols if c not in FIRST_COLUMNS and c not in last]
    ordered = [c for c in FIRST_COLUMNS if c in cols] + middle + [c for c in last if c in cols]
    sort = ['ano', 'id'] + [c for c in ('amostra', 'ficha') if c in cols]
    return df[ordered].sort_values(sort)


# Main

def main(src, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    raw, notes = read_year_sheets(src)

    # Visits (first sheet). Unit/plot columns are empty in the source and dropped.
    summary = pd.read_excel(src, sheet_name=0)
    summary.columns = [c.strip() for c in summary.columns]
    dropped = ['Unit management name (UG)', 'Unit management code', 'Plot']
    visits = summary.rename(columns={
        'ID_Hackathon': 'id', 'Monitoring year': 'ano', 'Type': 'regime', 'Region': 'regiao', 'Ciclo': 'ciclo',
        'Rot.': 'rotacao', 'Area': 'area_ha', 'Age (years)': 'idade_anos',
        'Mean annual increment (MAI) (via IAS)': 'acm', 'LCS': 'lcs'})
    visits = visits[['id', 'ano', 'regime', 'regiao', 'ciclo', 'rotacao', 'area_ha', 'idade_anos', 'acm', 'lcs']].copy()
    visits['ciclo'] = visits['ciclo'].astype('Int64')
    for c in ['regime', 'regiao', 'lcs']:
        visits[c] = visits[c].astype(str).str.strip()
    visits['acm'] = visits['acm'].round(2)
    # Coordinates: 'coord. X' holds the latitude and 'coord. Y' the longitude, in degrees-minutes-seconds.
    # All plots are in mainland Portugal (north, west), so longitude is negative.
    lat = summary['coord. X'].map(parse_coordinate)
    lon = summary['coord. Y'].map(parse_coordinate)
    visits['latitude'] = [round(v, 6) if v is not None else None for v, _ in lat]
    visits['longitude'] = [round(-v, 6) if v is not None else None for v, _ in lon]
    coord_issues = summary.loc[[h not in (None, 'W', 'O') for _, h in lon], ['ID_Hackathon', 'Monitoring year', 'coord. Y']]
    coord_issues = coord_issues.rename(columns={'ID_Hackathon': 'id', 'Monitoring year': 'ano', 'coord. Y': 'original'})
    context = visits[['id', 'regiao', 'regime', 'idade_anos']]

    # Leaf analysis. 'amostra' numbers repeated samples of the same visit.
    leaf = pd.DataFrame(raw['folha'])
    leaf['amostra'] = leaf.groupby('id').cumcount() + 1
    leaf['zona_homogenea'] = leaf['zona_homogenea'].map(normalise_zone) if 'zona_homogenea' in leaf else None
    leaf['parcela'] = leaf['parcela'].astype('string').str.strip() if 'parcela' in leaf else None
    leaf_long = to_long(leaf, LEAF_VARS, LEAF_UNITS, ['id', 'ano', 'amostra', 'material_genetico'])
    leaf_wide = leaf[['ano', 'id', 'amostra', 'material_genetico', 'parcela', 'zona_homogenea']
                     + [v for v in LEAF_VARS if v in leaf] + ['origem']].copy()
    for v in LEAF_VARS:
        if v in leaf_wide:
            leaf_wide[v] = leaf_wide[v].map(display_value)
    leaf_wide = leaf_wide.merge(context, on='id', how='left')

    # Soil analysis. Depth is '0-30' in some years and 30 in others.
    soil = pd.DataFrame(raw['solo'])
    soil['amostra'] = soil.groupby('id').cumcount() + 1
    soil['zona_homogenea'] = soil['zona_homogenea'].map(normalise_zone) if 'zona_homogenea' in soil else None
    soil['_prof_num'] = soil['profundidade'].map(lambda v: isinstance(v, (int, float)) and not pd.isna(v))
    soil['profundidade'] = soil['profundidade'].map(
        lambda v: None if pd.isna(v) else (str(v).replace(' ', '') if isinstance(v, str) else f'0-{v:g}'))
    soil_long = to_long(soil, SOIL_VARS, SOIL_UNITS, ['id', 'ano', 'amostra'])
    soil_wide = soil[['ano', 'id', 'amostra', 'zona_homogenea', 'profundidade', 'textura']
                     + [v for v in SOIL_VARS if v in soil] + ['origem']].copy()
    for v in SOIL_VARS:
        if v in soil_wide:
            soil_wide[v] = soil_wide[v].map(display_value)
    soil_wide = soil_wide.merge(context, on='id', how='left')
    lcs_check = (soil[['id', 'lcs']].dropna().merge(visits[['id', 'lcs']], on='id', suffixes=('_solo', '_obs'))
                 if 'lcs' in soil else pd.DataFrame())

    # Visual diagnosis (field form)
    visual = pd.DataFrame(raw['visual'])
    for c in visual.columns:
        if visual[c].dtype == object:
            visual[c] = visual[c].map(lambda v: re.sub(r'\s+', ' ', v).strip() if isinstance(v, str) else v)
    moved = visual[~visual['vitalidade_normal'].isin(['S', 'N']) & visual['vitalidade_normal'].notna()]
    for i in moved.index:  # free text typed in the S/N column goes to obs
        prev = visual.at[i, 'obs']
        visual.at[i, 'obs'] = (str(prev) + ' ' if pd.notna(prev) else '') + visual.at[i, 'vitalidade_normal']
        visual.at[i, 'vitalidade_normal'] = None
    form_cols = ['ano', 'id', 'vitalidade_normal', 'abrangencia', 'desordem_nao_nutricional',
                 'tipo_desordem', 'desordem_nutricional', 'obs']
    duplicated = visual.duplicated(form_cols, keep='first')
    removed = visual[duplicated][['ano', 'id', 'origem']]
    visual = visual[~duplicated].copy()
    visual['ficha'] = visual.groupby('id').cumcount() + 1
    cols = (['ano', 'id', 'ficha'] + (['material_genetico'] if 'material_genetico' in visual else [])
            + form_cols[2:] + ['origem'])
    visual = visual[cols].merge(visits[['id', 'regiao']], on='id', how='left')

    # Fabres et al. (2005) classes, and comparison with the RAIZ font colours
    age = dict(zip(visits['id'], visits['idade_anos']))
    leaf_long['classe'] = [leaf_class(r.variavel, r.valor, age.get(r.id), r.qualificador) for r in leaf_long.itertuples()]
    soil_long['classe'] = [soil_class(r.variavel, r.valor, r.qualificador) for r in soil_long.itertuples()]
    colour_table = []
    for kind, long in (('folha', leaf_long), ('solo', soil_long)):
        long['cor_raiz'] = long['_cor'].map(lambda c: RAIZ_COLOURS.get(c, 'sem cor'))
        d = long[long['classe'].notna() & (long['variavel'] != 'gsb_pct')].copy()  # RAIZ does not colour GSBe
        d['ok'] = d['classe'].map(EXPECTED_COLOUR) == d['cor_raiz']
        d['tipo'] = kind
        colour_table.append(d)
    colour_table = pd.concat(colour_table)
    leaf_long = leaf_long.drop(columns=['_cor', 'cor_raiz'])
    soil_long = soil_long.drop(columns=['_cor', 'cor_raiz'])
    leaf_wide = add_class_columns(leaf_wide, leaf_long, ['N', 'P', 'K', 'B'])
    soil_wide = add_class_columns(soil_wide, soil_long, ['P', 'K', 'B'])

    leaf_wide, soil_wide, visual = order_columns(leaf_wide), order_columns(soil_wide), order_columns(visual)
    leaf_long = leaf_long.sort_values(['ano', 'id', 'amostra'])
    soil_long = soil_long.sort_values(['ano', 'id', 'amostra'])
    ref = reference_table()

    quality = run_checks(visits=visits, leaf_wide=leaf_wide, soil_wide=soil_wide, visual=visual,
                         leaf_long=leaf_long, soil_long=soil_long, leaf=leaf, soil=soil, notes=notes,
                         moved=moved, removed=removed, dropped=dropped, summary=summary, lcs_check=lcs_check, coord_issues=coord_issues)
    quality = colour_checks(quality, colour_table)

    # 'origem' was only needed for the checks above
    for df in (leaf_wide, soil_wide, visual, leaf_long, soil_long):
        df.drop(columns='origem', inplace=True, errors='ignore')
    class_map = {('folha_tabela', r.id, r.amostra, r.variavel): r.classe for r in leaf_long.itertuples() if r.classe}
    class_map.update({('solo_tabela', r.id, r.amostra, r.variavel): r.classe for r in soil_long.itertuples() if r.classe})

    # Excel for reading
    xlsx = os.path.join(out_dir, 'eucanutri_visualizacao.xlsx')
    with pd.ExcelWriter(xlsx, engine='openpyxl') as w:
        leaf_wide.to_excel(w, sheet_name='folha_tabela', index=False)
        soil_wide.to_excel(w, sheet_name='solo_tabela', index=False)
        visual.to_excel(w, sheet_name='diagnose_visual', index=False)
        visits.to_excel(w, sheet_name='observacoes', index=False)
        ref.to_excel(w, sheet_name='referencia_classes', index=False)
        quality.to_excel(w, sheet_name='data_quality', index=False)
    format_workbook(xlsx, class_map)
    add_readme(xlsx, 'File for VIEWING the RAIZ data (2019–2025): one row per sample, the same columns every year, '
                     'colours = Fabres et al. (2005) class. Reading values: empty cell = not measured · '
                     '"< 5" = below the lab detection limit · "s/r" = result pending. Column names are in Portuguese; '
                     'the Description column gives the English meaning. The database is in eucanutri.sqlite (DBeaver) '
                     'and eucanutri.gpkg (QGIS).')

    # Databases
    tables = {'observacoes': visits, 'folha_long': leaf_long, 'solo_long': soil_long,
              'diagnose_visual': visual, 'referencia_classes': ref}
    fk_errors = write_sqlite(os.path.join(out_dir, 'eucanutri.sqlite'), tables)
    if fk_errors:
        print('WARNING: rows whose id is not in observacoes:', fk_errors[:5])
    write_geopackage(os.path.join(out_dir, 'eucanutri.gpkg'), tables)
    print('done:', out_dir)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'saida')
