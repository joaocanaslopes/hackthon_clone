"""README sheet for the Excel file: one dictionary table per sheet and a comment on every column header.

DIC holds, for each sheet: (title, description, [(column, description, unit, data type, values/notes), ...]).
"""
from openpyxl import load_workbook
from openpyxl.comments import Comment
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

PCT_DM = '% of leaf dry matter'
MGKG_DM = 'mg/kg of leaf dry matter'
CMOL = 'cmolc/kg of soil (centimoles of charge per kg)'
MGKG_SOIL = 'mg/kg of soil'
RANGE = lambda a, b=None: f'Adequate: {a}' + (f' (stands over 4 years: {b})' if b else '') + '. Fabres et al. 2005.'

YEAR = ('ano', 'Year (ano) the plot was visited and sampled.', '—', 'Integer', '2019 to 2025.')
ID = ('id', 'Visit ID (one plot in one year). Links this sheet to all the others.', '—', 'Integer', '1 to 144. Never repeats across years.')
REGION = ('regiao', 'Region (região) where the plot is located.', '—', 'Text', 'North, South, Interior, Tagus Valley and Sado.')
REGIME = ('regime', 'Stand type.', '—', 'Text', '1st rotation = new plantation; Coppice = regrowth after harvest.')
AGE = ('idade_anos', 'Tree age (idade) at sampling.', 'years', 'Decimal', 'Defines which reference range applies (up to 4 years or over 4).')

DIC = {
'folha_tabela': ('Leaf analysis', 'Results of the chemical analysis of leaves (folha = leaf). Each row is one leaf sample from one clone, '
                 'in one plot, in one year. Shows whether trees have enough nutrients. Cell colours show the Fabres et al. (2005) class, '
                 'same colours as RAIZ: red = very low, orange = low, green = medium (adequate), black = high, grey = very high.', [
    YEAR, ID, REGION, REGIME, AGE,
    ('amostra', 'Sample number within the visit (1, 2, 3…). The same clone can be sampled more than once (replicates, or different homogeneous zones). Key of a leaf sample = id + amostra.', '—', 'Integer', '1 to 6.'),
    ('material_genetico', 'Eucalyptus clone (genetic material) the leaves came from. One plot can have several clones.', '—', 'Text', 'GM01 to GM18.'),
    ('parcela', 'Plot code inside the visit (anonymised).', '—', 'Text', 'e.g. T001. Only some 2025 samples.'),
    ('zona_homogenea', 'Homogeneous zone(s) of the plot where the leaves were collected (zona homogénea, ZH).', '—', 'Text', 'e.g. "4", "1 e 2" (zones 1 and 2). 2023–2025 only.'),
    ('N', 'Nitrogen in leaves. Deficiency turns leaves yellow and slows growth.', PCT_DM, 'Decimal', RANGE('1.6–2.0', '1.4–1.6')),
    ('P', 'Phosphorus in leaves. Deficiency gives reddish/purple leaves.', PCT_DM, 'Decimal', RANGE('0.10–0.15', '0.08–0.12')),
    ('K', 'Potassium in leaves. Deficiency gives spots and necrosis on leaf margins.', PCT_DM, 'Decimal', RANGE('0.5–0.7', '0.4–0.6')),
    ('Ca', 'Calcium in leaves.', PCT_DM, 'Decimal', RANGE('0.3–0.6')),
    ('Mg', 'Magnesium in leaves.', PCT_DM, 'Decimal', RANGE('0.15–0.25', '0.1–0.2')),
    ('S', 'Sulphur in leaves.', PCT_DM, 'Decimal', 'Measured 2021–2025 only. No reference range.'),
    ('C', 'Carbon in leaves.', PCT_DM, 'Decimal', 'Measured in 2023 only. No reference range.'),
    ('B', 'Boron in leaves. Deficiency deforms and dries the shoots at the top of the crown.', MGKG_DM, 'Decimal', RANGE('20–40')),
    ('Cu', 'Copper in leaves.', MGKG_DM, 'Number or text', RANGE('2–10') + ' Some "< 0.5" values (below detection limit).'),
    ('Zn', 'Zinc in leaves.', MGKG_DM, 'Decimal', RANGE('6–12')),
    ('Fe', 'Iron in leaves.', MGKG_DM, 'Decimal', RANGE('20–50')),
    ('Mn', 'Manganese in leaves.', MGKG_DM, 'Decimal', RANGE('40–200')),
    ('classe_N', 'Concentration class of N in leaves (age-dependent). Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('classe_P', 'Concentration class of P in leaves (age-dependent). Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('classe_K', 'Concentration class of K in leaves (age-dependent). Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('classe_B', 'Concentration class of B in leaves (age-dependent). Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('origem', 'Source location in the original RAIZ Excel file: sheet and row (e.g. T2020!32). Use it to check any value against the source.', '—', 'Text', 'One per row.')]),
'solo_tabela': ('Soil analysis', 'Results of the chemical analysis of soil (solo = soil). Each row is the soil sample of one plot in one year. '
                'Shows how much of each nutrient the soil makes available to the tree. Empty cell = not measured that year. Cell colours = Fabres et al. (2005) fertility class.', [
    YEAR, ID, REGION, REGIME, AGE,
    ('amostra', 'Sample number within the visit. Normally 1; id 118 (2024) has two soil samples.', '—', 'Integer', '1 or 2.'),
    ('zona_homogenea', 'Homogeneous zone(s) of the plot where the soil was collected (zona homogénea, ZH). Used in 2025 instead of depth.', '—', 'Text', 'e.g. "1 e 2" (zones 1 and 2). 2025 only.'),
    ('profundidade', 'Soil layer sampled (depth), from the surface down to X cm.', 'cm', 'Text', 'e.g. 0-30 = from 0 to 30 cm. Measured 2019–2024.'),
    ('textura', 'Soil texture class (share of sand, silt and clay).', '—', 'Code', 'e.g. FL, FAA. 2021 only.'),
    ('ph_h2o', 'Soil pH measured in water. Below 7 = acidic.', 'unitless', 'Decimal', 'Measured every year.'),
    ('ce_dsm', 'Electrical conductivity: indicates the amount of salts in the soil.', 'dS/m', 'Decimal', '2024 and 2025 only.'),
    ('mo_pct', 'Soil organic matter (matéria orgânica).', '% of soil', 'Decimal', 'Measured every year.'),
    ('N', 'Total nitrogen in soil.', '% of soil', 'Decimal', '2024 and 2025 only.'),
    ('P', 'Available phosphorus in soil.', MGKG_SOIL, 'Number or text', 'Many "< 5" values = below the lab detection limit. "129.8*" = marked by RAIZ as an outlier.'),
    ('K', 'Exchangeable potassium (available to the plant).', CMOL, 'Number or text', 'Measured every year.'),
    ('Ca', 'Exchangeable calcium.', CMOL, 'Number or text', 'Measured every year.'),
    ('Mg', 'Exchangeable magnesium.', CMOL, 'Number or text', 'Measured every year.'),
    ('Na', 'Exchangeable sodium.', CMOL, 'Number or text', 'Many "< 0.04" = below the detection limit.'),
    ('gsb_pct', 'Base saturation: share of the soil exchange sites held by nutrients (K, Ca, Mg, Na).', '%', 'Decimal', 'Every year except 2020.'),
    ('B', 'Boron in soil.', MGKG_SOIL, 'Number or text', '2021 and 2023–2025. "s/r" = result pending.'),
    ('Cu', 'Copper in soil.', MGKG_SOIL, 'Number or text', '2021–2025.'),
    ('Zn', 'Zinc in soil.', MGKG_SOIL, 'Number or text', '2021–2025. Many "< 0.5".'),
    ('Fe', 'Iron in soil.', MGKG_SOIL, 'Decimal', '2021–2025.'),
    ('Mn', 'Manganese in soil.', MGKG_SOIL, 'Decimal', '2021–2025.'),
    ('terra_fina_pct', 'Fine earth: share of soil made of fine particles (no stones or gravel).', '%', 'Decimal', '2025 only.'),
    ('classe_P', 'Fertility class of soil P. Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('classe_K', 'Fertility class of soil K. Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('classe_B', 'Fertility class of soil B. Calculated.', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('origem', 'Source location in the original RAIZ Excel file: sheet and row (e.g. T2020!32). Use it to check any value against the source.', '—', 'Text', 'One per row.')]),
'diagnose_visual': ('Visual diagnosis', 'What the technician observed in the field, following the form in the Visual Guide. Each row is one '
                    'completed form. Says whether trees showed symptoms and whether these looked like pests, weather or nutrient deficiency.', [
    YEAR, ID, REGION,
    ('ficha', 'Form number within the visit. Some visits have 2–3 forms (see data_quality).', '—', 'Integer', '1 to 3.'),
    ('material_genetico', 'Clone observed (only recorded in 2025).', '—', 'Text', 'GM01 to GM18.'),
    ('vitalidade_normal', 'Form step 1: do the trees show normal vitality and appearance?', '—', 'Code', 'S = yes (sim); N = no (não).'),
    ('abrangencia', 'Step 2: are symptoms across the whole plot or only on some trees (extent)?', '—', 'Code', 'G = generalized; P = localized (few trees).'),
    ('desordem_nao_nutricional', 'Step 3: are there symptoms NOT caused by nutrients (pests, frost, drought…)?', '—', 'Code', 'CS = symptomatic; SS = asymptomatic.'),
    ('tipo_desordem', 'Step 3.1: type of non-nutritional disorder observed.', '—', 'Free text (PT)', 'Pests/diseases, frost, waterlogging, water stress, herbicide, other. Written in several ways.'),
    ('desordem_nutricional', 'Step 4: are there symptoms of nutrient deficiency?', '—', 'Code', 'CS = symptomatic; SS = asymptomatic.'),
    ('obs', 'Technician notes (observações). The only place where the suspected nutrient is named.', '—', 'Free text (PT)', 'e.g. "Compatível com carência em azoto e boro" (consistent with N and B deficiency).'),
    ('origem', 'Source location in the original RAIZ Excel file: sheet and row (e.g. T2020!32). Use it to check any value against the source.', '—', 'Text', 'One per row.')]),
'observacoes': ('Observations (plot visits)', 'General information about each visit: where the plot is, how old it is and how fast it grows. '
                'Each row is one plot in one year (144 in total). All other sheets link to this one through id.', [
    YEAR, ID, REGIME, REGION,
    ('ciclo', 'Management cycle of the plot.', '—', 'Integer', '1 to 3. Empty for the 20 visits of 2024.'),
    ('rotacao', 'Rotation: how many times the plot has been harvested and regrown.', '—', 'Integer', '1 = new plantation; 2 to 5 = coppice.'),
    ('area_ha', 'Plot area.', 'hectares (ha)', 'Decimal', '1.2 to 151.2.'),
    AGE,
    ('acm', 'Mean annual increment (MAI): how much the stand grows per year.', 'to confirm (likely m³/ha/year)', 'Decimal', '3.0 to 25.9.'),
    ('lcs', 'Land/soil class code of the plot.', '—', 'Code', 'e.g. X C567 S456. Meaning to confirm with RAIZ.'),
    ('latitude', 'Latitude of the plot, converted from the RAIZ degrees-minutes-seconds (coord. X).', 'decimal degrees (WGS84)', 'Decimal', '37.27 to 41.84 (north).'),
    ('longitude', 'Longitude of the plot, converted from the RAIZ degrees-minutes-seconds (coord. Y). Negative = west of Greenwich.', 'decimal degrees (WGS84)', 'Decimal', '-9.24 to -6.97 (west).')]),
'folha_long': ('Leaf analysis', 'Leaf analysis results with one row per nutrient measured. Key: id + amostra + variavel. '
               'This format does not change when new nutrients are added, so tools and scripts can read it every year.', [
    ID, YEAR,
    ('amostra', 'Sample number within the visit. Key of each row = id + amostra + variavel.', '—', 'Integer', '1 to 6.'),
    ('material_genetico', 'Clone the leaves came from.', '—', 'Text', 'GM01 to GM18.'),
    ('variavel', 'Nutrient measured (variable).', '—', 'Text', 'N, P, K, Ca, Mg, S, C, B, Cu, Zn, Fe, Mn.'),
    ('valor', 'Result as a number, ready for calculations (value).', 'see unidade column', 'Decimal', ''),
    ('qualificador', 'Flags special values (qualifier).', '—', 'Text', 'Empty = normal value; < = below detection limit; pendente = no result yet.'),
    ('valor_original', 'Value exactly as it appeared in the RAIZ Excel file.', '—', 'Text', 'For auditing.'),
    ('unidade', 'Unit of the value.', '—', 'Text', '% or mg/kg.'),
    ('classe', 'Fabres et al. (2005) class of the value. Empty when the variable has no reference table or the value cannot be classified (e.g. "< x" spanning two classes).', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('origem', 'Source location in the original RAIZ Excel file: sheet and row (e.g. T2020!32). Use it to check any value against the source.', '—', 'Text', 'One per row.')]),
'solo_long': ('Soil analysis', 'Soil analysis results with one row per variable measured. Key: id + amostra + variavel. '
              '"< 5" is stored as a number (5) plus a qualifier (<), so valor is always numeric.', [
    ID, YEAR,
    ('amostra', 'Sample number within the visit. Key of each row = id + amostra + variavel.', '—', 'Integer', '1 or 2.'),
    ('variavel', 'Variable measured.', '—', 'Text', 'ph_h2o, mo_pct, P, K, Ca, Mg, Na, B…'),
    ('valor', 'Result as a number, ready for calculations (value).', 'see unidade column', 'Decimal', 'Empty if the result is pending.'),
    ('qualificador', 'Flags special values (qualifier).', '—', 'Text', 'Empty = normal value; < = below detection limit; pendente = s/r; outlier = marked with * by RAIZ.'),
    ('valor_original', 'Value exactly as it appeared in the RAIZ Excel file.', '—', 'Text', 'e.g. "< 0.04".'),
    ('unidade', 'Unit of the value.', '—', 'Text', '%, mg/kg, cmolc/kg, dS/m; pH for ph_h2o.'),
    ('classe', 'Fabres et al. (2005) class of the value. Empty when the variable has no reference table or the value cannot be classified (e.g. "< x" spanning two classes).', '—', 'Text', 'Muito baixa (very low) / Baixa (low) / Média (medium = adequate) / Alta (high) / Muito alta (very high). Fabres et al. 2005, see referencia_classes.'),
    ('origem', 'Source location in the original RAIZ Excel file: sheet and row (e.g. T2020!32). Use it to check any value against the source.', '—', 'Text', 'One per row.')]),
'referencia_classes': ('Reference classes', 'Limits of the fertility/concentration classes for E. globulus from Fabres et al. (2005), RAIZ: '
                       'Quadros 15, 16 and 19 (soil) and 20, 21 (leaf). A value belongs to a class when minimo_incl <= value < maximo_excl.', [
    ('tipo', 'Leaf (folha) or soil (solo).', '—', 'Text', 'folha / solo'),
    ('idade', 'Stand age the limits apply to (leaf only).', 'years', 'Text', '1-4 anos, >4 anos, todas'),
    ('variavel', 'Nutrient or variable.', '—', 'Text', 'N, P, K, Ca, Mg, B, Cu, Zn, Fe, Mn, gsb_pct'),
    ('classe', 'Class name.', '—', 'Text', 'Muito baixa, Baixa, Média, Alta, Muito alta'),
    ('ordem', 'Order of the class, from 1 (very low) to 5 (very high).', '—', 'Integer', '1 to 5'),
    ('minimo_incl', 'Lower limit (included). Empty = no lower limit.', 'see unidade', 'Decimal', ''),
    ('maximo_excl', 'Upper limit (excluded). Empty = no upper limit.', 'see unidade', 'Decimal', ''),
    ('unidade', 'Unit of the limits.', '—', 'Text', '%, mg/kg, cmolc/kg')]),
'data_quality': ('Data quality log', 'Every problem found in the RAIZ data: what was fixed automatically and what is still open. Each row says where the '
                 'problem is, how many cases and which ids, and what to do. Sorted by status: to check first, fixed last.', [
    ('estado', 'Status of the problem.', '—', 'Text', 'A verificar = to check · Perguntar à RAIZ = ask RAIZ · A decidir (equipa) = team decision · Limitação = limitation, not an error · Corrigido = fixed by the script · Validado = check passed.'),
    ('categoria', 'Type of problem.', '—', 'Text', 'Em falta = missing · Inconsistência = inconsistent · Valor suspeito = suspicious value · Duplicado = duplicate · Estrutura = structure · Ligação = broken link.'),
    ('folha', 'Sheet where the problem is.', '—', 'Text', ''),
    ('coluna', 'Column(s) affected.', '—', 'Text', ''),
    ('problema', 'Description of the problem (in Portuguese).', '—', 'Text', ''),
    ('n_casos', 'Number of rows or values affected.', '—', 'Integer', ''),
    ('ids (ano)', 'Visits affected, as id (year).', '—', 'Text', ''),
    ('acao', 'What was done, or what is proposed.', '—', 'Text', '')]),
}

GREEN, LIGHT, LINE = 'FF2F5D50', 'FFE3EFE9', 'FFD0D7D3'
HDR = ['Column', 'Description', 'Unit', 'Data type', 'Example', 'Values / notes']
WIDTHS = [29, 52, 26, 15, 20, 46]

def add_readme(path, intro):
    wb = load_workbook(path)
    sheets = [s for s in DIC if s in wb.sheetnames]
    for old in ('LEIA-ME', 'README'):
        if old in wb.sheetnames: del wb[old]
    ws = wb.create_sheet('README', 0); ws.sheet_properties.tabColor = GREEN; ws.sheet_view.showGridLines = False
    wrap = Alignment(wrap_text=True, vertical='top', horizontal='left'); line = Border(bottom=Side(style='thin', color=LINE))
    ws['A1'] = 'Data dictionary — EucaNutri (RAIZ, 2019–2025)'; ws['A1'].font = Font(bold=True, size=16, color=GREEN)
    ws['A2'] = intro
    ws.merge_cells('A2:F2'); ws['A2'].alignment = wrap; ws.row_dimensions[2].height = 46
    # Sheet index
    r = 4
    ws.cell(r, 1, 'Sheets in this file').font = Font(bold=True, size=13, color=GREEN); r += 1
    for j, h in enumerate(['Sheet', 'What it shows', '', '', 'Rows'], 1):
        if h or j == 5:
            c = ws.cell(r, j, h); c.font = Font(bold=True, color='FFFFFFFF')
        ws.cell(r, j).fill = PatternFill('solid', fgColor=GREEN)
    ws.cell(r, 6).fill = PatternFill('solid', fgColor=GREEN); r += 1
    for sheet in sheets:
        title, desc, _ = DIC[sheet]
        ws.cell(r, 1, sheet).font = Font(bold=True, name='Consolas'); ws.cell(r, 1).alignment = wrap
        ws.cell(r, 2, f'{title}: ' + desc.split('. ')[0] + '.').alignment = wrap
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        ws.cell(r, 5, wb[sheet].max_row - 1).alignment = wrap
        for j in range(1, 7): ws.cell(r, j).border = line
        ws.row_dimensions[r].height = 30; r += 1
    r += 1
    lookup = {}
    for sheet in sheets:
        title, desc, cols = DIC[sheet]
        data = wb[sheet]; heads = [c.value for c in data[1]]
        t = ws.cell(r, 1, f'{sheet} — {title}'); t.font = Font(bold=True, size=13, color=GREEN); r += 1
        d = ws.cell(r, 1, desc); d.alignment = wrap; d.fill = PatternFill('solid', fgColor=LIGHT)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        ws.row_dimensions[r].height = 15 * (len(desc) // 160 + 1) + 6; r += 1
        for j, h in enumerate(HDR, 1):
            c = ws.cell(r, j, h); c.font = Font(bold=True, color='FFFFFFFF'); c.fill = PatternFill('solid', fgColor=GREEN)
        r += 1
        for name, desc_col, unit, dtype, notes in cols:
            if name not in heads: continue
            k = heads.index(name) + 1  # first non-empty value as example
            example = next((data.cell(i, k).value for i in range(2, data.max_row + 1) if data.cell(i, k).value not in (None, '')), '')
            example = str(example)
            example = example[:34] + '…' if len(example) > 34 else example
            for j, v in enumerate([name, desc_col, unit, dtype, example, notes], 1):
                c = ws.cell(r, j, v); c.alignment = wrap; c.border = line
                if j == 1: c.font = Font(bold=True, name='Consolas')
            ws.row_dimensions[r].height = 15 * max(len(desc_col) // 50, len(notes) // 44, len(unit) // 24, 0) + 18
            lookup[(sheet, name)] = (desc_col, unit, notes)
            r += 1
        r += 2
    for col, w in zip('ABCDEF', WIDTHS): ws.column_dimensions[col].width = w
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    # Header comments in the data sheets
    for s in sheets:
        for cell in wb[s][1]:
            k = lookup.get((s, cell.value))
            if k:
                cell.comment = Comment(k[0] + (f'\nUnit: {k[1]}' if k[1] != '—' else '') + (f'\n{k[2]}' if k[2] else ''),
                                       'EucaNutri', width=280, height=120)
    wb.active = 0
    wb.save(path)

