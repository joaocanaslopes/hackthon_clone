"""Data quality checks. Each problem becomes one row of the data_quality sheet (text in Portuguese)."""
import pandas as pd



def format_ids(df, limit=40):
    """'id (year)' list, cut after `limit` items."""
    pairs = sorted({(int(a), int(i)) for a, i in zip(df['ano'], df['id'])})
    s = ', '.join(f'{i} ({a})' for a, i in pairs[:limit])
    return s + (f' … (+{len(pairs) - limit})' if len(pairs) > limit else '')


STATUS_ORDER = {'A verificar': 0, 'Perguntar à RAIZ': 1, 'A decidir (equipa)': 2, 'Limitação': 3, 'Corrigido': 4, 'Validado': 5}


def sort_by_status(df):
    return df.sort_values('estado', key=lambda s: s.map(STATUS_ORDER), kind='stable').reset_index(drop=True)


def run_checks(visits, leaf_wide, soil_wide, visual, leaf_long, soil_long, leaf, soil, notes, moved, removed, dropped, summary, lcs_check, coord_issues=None):
    rows = []

    def add(estado, categoria, folha, coluna, problema, n, ids, acao):
        rows.append({'estado': estado, 'categoria': categoria, 'folha': folha, 'coluna': coluna, 'problema': problema,
                     'n_casos': n, 'ids (ano)': ids, 'acao': acao})

    # Fixed by the cleaning script
    repeated = leaf.groupby(['id', 'material_genetico']).filter(lambda g: len(g) > 1)
    add('Corrigido', 'Estrutura', 'folha_tabela', 'amostra',
        'Vários registos do mesmo clone no mesmo id (repetições em 2020–2021; zonas homogéneas diferentes em 2023–2025). '
        'Sem uma chave de amostra, estes registos pareciam duplicados.', len(repeated), format_ids(repeated),
        'Criada a coluna amostra (1, 2, 3…). Chave da amostra foliar = id + amostra. Todas as linhas do original foram mantidas.')
    add('Corrigido', 'Em falta', 'observacoes', ', '.join(dropped),
        'Colunas vazias no original: unidade de gestão e parcela só preenchidas no id 1 (AAA / 50000 / T000_EG, valores de exemplo).',
        len(summary), 'todos', 'Colunas removidas. Dados anonimizados pela RAIZ (acordo de confidencialidade).')
    if coord_issues is not None and len(coord_issues):
        add('Corrigido', 'Inconsistência', 'observacoes', 'longitude',
            'Longitude marcada com "S" (sul), que não se aplica a longitudes. Todas as parcelas estão em Portugal continental, a oeste de Greenwich: '
            + '; '.join(f'{r.id} ({r.ano}): {r.original}' for r in coord_issues.itertuples()) + '.',
            len(coord_issues), format_ids(coord_issues), 'Tratada como oeste (W), como as restantes. Confirmar com a RAIZ.')
    if len(moved):
        add('Corrigido', 'Inconsistência', 'diagnose_visual', 'vitalidade_normal',
            'Texto livre escrito na coluna da vitalidade, que só aceita S ou N.', len(moved), format_ids(moved),
            'Texto movido para obs; vitalidade_normal ficou vazia.')
    if len(removed):
        add('Corrigido', 'Duplicado', 'diagnose_visual', '(linha inteira)', 'Ficha de campo repetida, com todas as respostas iguais.',
            len(removed), format_ids(removed), 'Cópia removida (ficou a primeira). Linhas de origem: ' + ', '.join(removed['origem']))
    for sheet, row, what, text in notes:
        if text.startswith('Critical range'):
            add('Corrigido', 'Estrutura', 'solo_tabela', '—', f'Linha de faixas de referência no meio dos dados ({sheet}!{row}).', 1, '—',
                'Ignorada nos dados. As faixas de referência estão no README.'); continue
        if text.strip() == '*outlier':
            continue
        add('Corrigido' if 'juntada' in what else 'A verificar', 'Estrutura', 'diagnose_visual' if 'obs' in what else sheet, '—',
            f'Linha sem id no Excel original ({sheet}!{row}): "{text[:120]}"', 1, '—',
            'Juntada às observações da ficha anterior.' if 'juntada' in what else 'Nota mantida só aqui; confirmar com a RAIZ a que valor se refere.')
    all_values = pd.concat([leaf_long, soil_long])
    censored = all_values[all_values['qualificador'] == '<']
    no_space = censored['valor_original'].str.match(r'^<\d')
    add('Corrigido', 'Inconsistência', 'folha_long, solo_long', 'valor_original',
        f'Valores abaixo do limite de deteção escritos de duas formas ("<0.04" em {int(no_space.sum())} casos, "< 0.04" em {int((~no_space).sum())}).',
        len(censored), format_ids(censored), 'Separados em valor (número) + qualificador "<". Nas tabelas largas aparecem sempre como "< 0.04".')
    numeric_depth = soil[soil['_prof_num']]
    add('Corrigido', 'Inconsistência', 'solo_tabela', 'profundidade',
        'Profundidade escrita como intervalo ("0-30") em alguns anos e só como número ("30") noutros.', len(numeric_depth), ', '.join(map(str, sorted(numeric_depth['ano'].unique()))),
        'Tudo convertido para o formato "0-30" (cm).')
    if 'zona_homogenea' in leaf:
        add('Corrigido', 'Inconsistência', 'folha_tabela, solo_tabela', 'zona_homogenea',
            'Zonas homogéneas escritas com separadores diferentes ("1 e 2", "6/7", "6 e 8 " com espaço, "-").',
            int(leaf['zona_homogenea'].notna().sum() + soil['zona_homogenea'].notna().sum()), ', '.join(map(str, sorted(set(leaf[leaf.zona_homogenea.notna()].ano) | set(soil[soil.zona_homogenea.notna()].ano)))),
            'Normalizado para "6 e 7"; "-" passou a vazio.')
    add('Corrigido', 'Inconsistência', 'todas', 'nomes das colunas',
        'O nome e a ordem das colunas mudam de ano para ano no original (ex.: "Depth" / "Sampling depth"; "OM" / "OM (%)").', 7, '2019–2025',
        'Nomes padronizados e iguais em todos os anos.')

    # Structure and links between tables
    visit_ids = set(visits['id'])
    for name, df in [('folha_tabela', leaf_wide), ('solo_tabela', soil_wide)]:
        missing = visits[~visits['id'].isin(df['id'])]
        if len(missing):
            add('Perguntar à RAIZ', 'Em falta', name, '(linha inteira)', 'Visita sem nenhuma análise nesta folha.', len(missing), format_ids(missing),
                'Confirmar se a análise não foi feita ou se falta no ficheiro.')
    orphan = pd.concat([d[~d['id'].isin(visit_ids)] for d in (leaf_wide, soil_wide, visual)])
    if len(orphan):
        add('A verificar', 'Ligação', 'várias', 'id', 'id que não existe em observacoes.', len(orphan), format_ids(orphan), 'Corrigir o id.')
    multi_soil = soil.groupby('id').filter(lambda g: len(g) > 1)
    if len(multi_soil):
        add('Perguntar à RAIZ', 'Estrutura', 'solo_tabela', 'amostra',
            'Duas análises de solo para o mesmo id, sem nada que as distinga (mesma profundidade, sem zona). Na análise foliar, o mesmo id tem as zonas 8 e 6, por isso devem ser uma análise por zona.',
            len(multi_soil), format_ids(multi_soil), 'Mantidas as duas (amostra 1 e 2). Confirmar com a RAIZ a zona de cada uma.')
    for col in ['regiao', 'regime']:
        for name, df in [('folha', leaf), ('solo', soil)]:
            if col in df:
                m = df[['id', 'ano', col]].merge(visits[['id', col]], on='id', suffixes=('', '_obs'))
                bad = m[m[col].astype(str).str.strip() != m[col + '_obs'].astype(str).str.strip()]
                if len(bad):
                    add('A verificar', 'Inconsistência', f'{name} vs observacoes', col, f'{col} diferente entre a folha de {name} e o resumo.',
                        len(bad), format_ids(bad), 'Ver qual está certo.')
    if len(lcs_check):
        bad = lcs_check[lcs_check['lcs_solo'].str.strip() != lcs_check['lcs_obs'].str.strip()]
        if len(bad):
            add('A verificar', 'Inconsistência', 'solo vs observacoes', 'lcs', 'LCS dominante no solo diferente do LCS no resumo.',
                len(bad), ', '.join(map(str, bad['id'])), 'Ver qual está certo.')

    # Visual diagnosis form
    v = visual
    multi = v.groupby('id').filter(lambda g: len(g) > 1)
    conflicting = multi.groupby('id').filter(lambda g: g[['vitalidade_normal', 'abrangencia', 'desordem_nao_nutricional',
                                                   'desordem_nutricional']].nunique(dropna=False).max() > 1)
    add('A decidir (equipa)', 'Estrutura', 'diagnose_visual', 'ficha',
        f'Várias fichas de campo para o mesmo id no mesmo ano; em {conflicting["id"].nunique()} desses ids as respostas não coincidem.',
        multi['id'].nunique(), format_ids(multi.drop_duplicates('id')),
        'Decidir se cada ficha corresponde a uma zona do talhão (e pedir essa informação) ou qual ficha vale para o talhão.')
    rules = [
        ((v['vitalidade_normal'] == 'N') & v['abrangencia'].isna(), 'abrangencia', 'Vitalidade não normal mas sem abrangência dos sintomas.'),
        ((v['vitalidade_normal'] == 'S') & (v['desordem_nutricional'] == 'CS'), 'desordem_nutricional', 'Vitalidade normal mas com sintomas de desordem nutricional.'),
        ((v['desordem_nao_nutricional'] == 'SS') & v['tipo_desordem'].notna(), 'tipo_desordem', 'Marcado sem sintomas não nutricionais, mas com tipo de desordem preenchido.'),
        ((v['desordem_nao_nutricional'] == 'CS') & v['tipo_desordem'].isna(), 'tipo_desordem', 'Com sintomas não nutricionais, mas sem tipo de desordem.'),
        (v[['vitalidade_normal', 'desordem_nao_nutricional', 'desordem_nutricional']].isna().any(axis=1), 'vitalidade / desordens',
         'Ficha com passos obrigatórios por preencher.'),
    ]
    for mask, col, text in rules:
        if mask.sum():
            add('A verificar', 'Inconsistência', 'diagnose_visual', col, text, int(mask.sum()), format_ids(v[mask]), 'Confirmar com a ficha em papel ou com o técnico.')
    n_types = v['tipo_desordem'].nunique()
    add('A decidir (equipa)', 'Inconsistência', 'diagnose_visual', 'tipo_desordem',
        f'Texto livre com {n_types} grafias diferentes para cerca de 6 categorias da ficha (ex.: "Pragas/doenças", "Pragas e doenças (mycosp,)").',
        int(v['tipo_desordem'].notna().sum()), 'vários', 'Criar colunas verdadeiro/falso por categoria: pragas_doencas, geada, encharcamento, restricao_hidrica, herbicida, outros.')

    # Values
    outliers = all_values[all_values['qualificador'] == 'outlier']
    if len(outliers):
        add('A verificar', 'Valor suspeito', 'solo_tabela', ', '.join(outliers['variavel'].unique()),
            f'Valor marcado pela própria RAIZ com "*" (legenda "*outlier"): {", ".join(outliers["valor_original"])}.', len(outliers), format_ids(outliers),
            'Mantido com qualificador "outlier". Excluir das análises ou confirmar com a RAIZ.')
    pending = all_values[all_values['qualificador'] == 'pendente']
    if len(pending):
        add('Perguntar à RAIZ', 'Em falta', 'solo_tabela', ', '.join(sorted(pending['variavel'].unique())),
            'Resultado de laboratório pendente ("s/r").', len(pending), format_ids(pending), 'Pedir o resultado ou tratar como em falta.')
    years = soil_long.groupby('variavel')['ano'].agg(lambda s: sorted(s.unique()))
    partial = years[years.map(len) < 7]
    add('Limitação', 'Em falta', 'solo_tabela', ', '.join(partial.index),
        'Variáveis que não foram medidas em todos os anos: ' + '; '.join(f'{k} {min(a)}–{max(a)}' if len(a) == max(a) - min(a) + 1 else f'{k} {", ".join(map(str, a))}' for k, a in partial.items()) + '.',
        len(partial), '—', 'Não é erro (o laboratório acrescentou análises). Limita comparações entre anos.')
    leaf_years = leaf_long.groupby('variavel')['ano'].agg(lambda s: sorted(s.unique()))
    leaf_partial = leaf_years[leaf_years.map(len) < 7]
    if len(leaf_partial):
        add('Limitação', 'Em falta', 'folha_tabela', ', '.join(leaf_partial.index),
            'Nutrientes foliares que não foram medidos em todos os anos: ' + '; '.join(f'{k} {", ".join(map(str, a))}' for k, a in leaf_partial.items()) + '.',
            len(leaf_partial), '—', 'Não é erro. Sem faixa de referência no guia para S e C.')
    no_cycle = visits[visits['ciclo'].isna()]
    if len(no_cycle):
        add('Perguntar à RAIZ', 'Em falta', 'observacoes', 'ciclo', 'Ciclo por preencher.', len(no_cycle), format_ids(no_cycle), 'Pedir o valor.')
    add('Perguntar à RAIZ', 'Em falta', 'observacoes', 'acm', 'Unidade do acréscimo médio anual (MAI) não indicada.', len(visits), 'todos', 'Confirmar unidade (provavelmente m³/ha/ano).')
    add('Perguntar à RAIZ', 'Em falta', 'observacoes', 'lcs', 'Significado do código LCS (ex.: "X C567 S456") não explicado.', visits['lcs'].nunique(), '—', 'Pedir a legenda.')
    add('Perguntar à RAIZ', 'Em falta', 'observacoes', 'id', 'O id muda todos os anos: não há um identificador do talhão que permita seguir o mesmo talhão no tempo.',
        len(visits), 'todos', 'Perguntar se existe um código de talhão estável (mesmo anonimizado).')

    # Outliers (robust z-score > 5) and years whose median is far from the rest
    for name, long in [('folha_long', leaf_long), ('solo_long', soil_long)]:
        d = long[long['qualificador'].isna() & long['valor'].notna()].copy()
        g = d.groupby('variavel')['valor']
        med = g.transform('median'); mad = g.transform(lambda s: (s - s.median()).abs().median())
        d['z'] = (d['valor'] - med) / (1.4826 * mad.replace(0, float('nan')))
        out = d[d['z'].abs() > 5]
        for var, group in out.groupby('variavel'):
            vals = ', '.join(f'{x:g}' for x in group['valor'].head(6))
            add('A verificar', 'Valor suspeito', name.replace('_long', '_tabela'), var,
                f'Valor muito afastado dos restantes (mediana {d[d.variavel == var]["valor"].median():g} {group["unidade"].iloc[0]}; valores: {vals}).',
                len(group), format_ids(group), 'Confirmar no boletim do laboratório (erro de digitação ou unidade?).')
        year_median = d.groupby(['variavel', 'ano'])['valor'].median().reset_index()
        overall_median = d.groupby('variavel')['valor'].median()
        for _, r in year_median.iterrows():
            if overall_median[r['variavel']] and abs(r['valor'] / overall_median[r['variavel']] - 1) > 0.35 and (d[(d.variavel == r.variavel) & (d.ano == r.ano)].shape[0] >= 10):
                if name == 'folha_long' and r['variavel'] in ('N', 'P', 'K', 'B', 'Ca', 'Mg'):
                    add('A verificar', 'Valor suspeito', name.replace('_long', '_tabela'), r['variavel'],
                        f'Em {int(r["ano"])} a mediana de {r["variavel"]} ({r["valor"]:g}) afasta-se mais de 35% da mediana de todos os anos ({overall_median[r["variavel"]]:g}).',
                        int(d[(d.variavel == r.variavel) & (d.ano == r.ano)].shape[0]), str(int(r['ano'])),
                        'Perguntar se mudou o laboratório ou o método nesse ano.')
    return sort_by_status(pd.DataFrame(rows))


def colour_checks(quality, colour_table):
    """Compare the computed Fabres class with the font colour RAIZ gave each value."""
    rows = []
    for kind, g in colour_table.groupby('tipo'):
        rows.append({'estado': 'Validado', 'categoria': 'Validação', 'folha': f'{kind}_long', 'coluna': 'classe',
                  'problema': f'Classe calculada com as tabelas de Fabres et al. (2005) comparada com a cor de cada célula no Excel da RAIZ: '
                              f'{int(g.ok.sum())} de {len(g)} valores coincidem ({100 * g.ok.mean():.1f}%).',
                  'n_casos': len(g), 'ids (ano)': 'todos', 'acao': 'Confirma que lemos bem o Excel e as unidades. As diferenças estão listadas abaixo.'})
        bad = g[~g.ok]
        for var, b in bad.groupby('variavel'):
            pat = '; '.join(f'calculado {c} / RAIZ {r}: {n}' for (c, r), n in b.groupby(['classe', 'cor_raiz']).size().items())
            rows.append({'estado': 'A verificar', 'categoria': 'Inconsistência', 'folha': f'{kind}_tabela', 'coluna': var,
                      'problema': f'Classe calculada diferente da cor usada pela RAIZ ({pat}).', 'n_casos': len(b),
                      'ids (ano)': format_ids(b), 'acao': 'Perguntar à RAIZ que limites usaram (ex.: "Alta" pintada de verde = consideram adequado).'})
    return sort_by_status(pd.concat([quality, pd.DataFrame(rows)], ignore_index=True))
