"""Fertility / concentration classes for E. globulus (Fabres et al. 2005, RAIZ).

Tables 15, 16 and 19 (soil) and 20, 21 (leaf). A value is in a class when lower <= value < upper.
Class names stay in Portuguese because they are written to the data.
"""
import pandas as pd

CLASSES = ['Muito baixa', 'Baixa', 'Média', 'Alta', 'Muito alta']

# Limits between classes: [very low|low, low|medium, medium|high, high|very high]. None = class does not exist.
# Leaf: N, P, K, Ca, Mg in %; B, Cu, Zn, Fe, Mn in mg/kg. Limits depend on stand age.
LEAF = {
    '1-4': {'N': [1.2, 1.6, 2.0, 2.8], 'P': [0.05, 0.10, 0.15, 0.25], 'K': [0.40, 0.50, 0.70, 1.50],
            'Ca': [0.20, 0.30, 0.60, 1.20], 'Mg': [0.10, 0.15, 0.25, 0.50], 'B': [10, 20, 40, 80],
            'Cu': [0.5, 2.0, 10, 20], 'Zn': [2, 6, 12, 24], 'Fe': [10, 20, 50, 100], 'Mn': [20, 40, 200, 400]},
    '>4':  {'N': [1.0, 1.4, 1.6, 2.0], 'P': [0.05, 0.08, 0.12, 0.20], 'K': [0.30, 0.40, 0.60, 1.20],
            'Ca': [0.20, 0.30, 0.60, 1.20], 'Mg': [0.05, 0.10, 0.20, 0.40], 'B': [10, 20, 40, 80],
            'Cu': [0.5, 2.0, 10, 20], 'Zn': [2, 6, 12, 24], 'Fe': [10, 20, 50, 100], 'Mn': [20, 40, 200, 400]},
}
# Soil: P in mg/kg (Egner-Riehm); K, Ca, Mg in cmolc/kg; B, Cu, Zn, Fe, Mn in mg/kg; base saturation in %.
SOIL = {
    'P': [5, 10, 25, 50], 'K': [0.041, 0.103, 0.192, 0.308], 'Ca': [0.15, 0.35, 0.80, 1.5], 'Mg': [0.05, 0.10, 0.20, 0.50],
    'B': [0.5, 1.0, 5.0, None], 'Cu': [0.2, 0.5, 5.0, None], 'Zn': [1, 2, 10, None], 'Fe': [5, 10, 40, None],
    'Mn': [40, 80, 300, None], 'gsb_pct': [15, 25, 50, 75],
}


def classify(limits, value, qualifier=None):
    """Class of a value. A '< x' value is only classified when x falls inside the lowest possible class."""
    if limits is None or value is None or pd.isna(value) or qualifier == 'pendente':
        return None
    cuts = [c for c in limits if c is not None]
    if qualifier == '<':
        for i, c in enumerate(cuts):
            if value <= c:
                return CLASSES[i]
        return None
    return CLASSES[sum(value >= c for c in cuts)]


def leaf_class(variable, value, age, qualifier=None):
    group = '>4' if age is not None and age > 4 else '1-4'
    return classify(LEAF[group].get(variable), value, qualifier)


def soil_class(variable, value, qualifier=None):
    return classify(SOIL.get(variable), value, qualifier)


def reference_table():
    """All limits as a long table (referencia_classes)."""
    rows = []

    def add(kind, age, variable, limits, unit):
        cuts = [None] + limits + [None]
        for i, name in enumerate(CLASSES):
            low, high = cuts[i], cuts[i + 1]
            if i > 0 and low is None:
                continue
            if i == 4 and limits[3] is None:
                continue
            if i == 3 and limits[3] is None:
                high = None
            rows.append({'tipo': kind, 'idade': age, 'variavel': variable, 'classe': name, 'ordem': i + 1,
                         'minimo_incl': low, 'maximo_excl': high, 'unidade': unit})

    for group, table in LEAF.items():
        for v, limits in table.items():
            add('folha', group + ' anos', v, limits, '%' if v in ('N', 'P', 'K', 'Ca', 'Mg') else 'mg/kg')
    soil_units = {'P': 'mg/kg', 'K': 'cmolc/kg', 'Ca': 'cmolc/kg', 'Mg': 'cmolc/kg', 'gsb_pct': '%'}
    for v, limits in SOIL.items():
        add('solo', 'todas', v, limits, soil_units.get(v, 'mg/kg'))
    return pd.DataFrame(rows)
