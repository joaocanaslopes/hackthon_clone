"""Excel styling: header colours, filters, column widths and Fabres class colours."""
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

GREEN = 'FF2F5D50'
# Same colours as the RAIZ file: red = very low, orange = low, green = medium, black = high
CLS = {'Muito baixa': ('FFC00000', 'FFF8D7D7'), 'Baixa': ('FFC55A11', 'FFFCE4D6'), 'Média': ('FF1E7B3C', 'FFE2EFDA'),
       'Alta': ('FF000000', None), 'Muito alta': ('FF000000', 'FFEDEDED')}
WIDE_TEXT = {  # columns with long text
    'obs': 70, 'problema': 70, 'acao': 55, 'ids (ano)': 40, 'tipo_desordem': 32, 'coluna': 24, 'folha': 20, 'origem': 11}

def format_workbook(path, class_map):
    wb = load_workbook(path)
    for ws in wb.worksheets:
        hdr = [c.value for c in ws[1]]
        for c in ws[1]:
            c.font = Font(bold=True, color='FFFFFFFF'); c.fill = PatternFill('solid', fgColor=GREEN)
            c.alignment = Alignment(vertical='center')
        ws.freeze_panes = 'A2' if ws.title in ('data_quality', 'referencia_classes') else 'C2'
        ws.auto_filter.ref = ws.dimensions
        for i, h in enumerate(hdr, 1):
            ws.column_dimensions[get_column_letter(i)].width = WIDE_TEXT.get(h, max(9, min(18, len(str(h)) + 3)))
            if h in WIDE_TEXT and h != 'origem':
                for (cell,) in ws.iter_rows(min_row=2, min_col=i, max_col=i):
                    cell.alignment = Alignment(wrap_text=True, vertical='top')
    for sheet in [s for s in ('folha_tabela', 'solo_tabela') if s in wb.sheetnames]:
        ws = wb[sheet]; hdr = [c.value for c in ws[1]]
        iid, iam = hdr.index('id') + 1, hdr.index('amostra') + 1
        for r in range(2, ws.max_row + 1):
            key = (ws.cell(r, iid).value, ws.cell(r, iam).value)
            for j, h in enumerate(hdr, 1):
                cls = class_map.get((sheet, key[0], key[1], h))
                if h and h.startswith('classe_'): cls = ws.cell(r, j).value
                if cls in CLS:
                    fg, bg = CLS[cls]; c = ws.cell(r, j)
                    c.font = Font(color=fg, bold=cls in ('Muito baixa', 'Baixa', 'Média'))
                    if bg: c.fill = PatternFill('solid', fgColor=bg)
    if 'data_quality' not in wb.sheetnames:
        wb.save(path); return
    dq = wb['data_quality']
    tint = {'A verificar': 'FFFCE4D6', 'Perguntar à RAIZ': 'FFFFF2CC', 'A decidir (equipa)': 'FFDDEBF7', 'Limitação': 'FFEDEDED',
            'Corrigido': 'FFE2EFDA', 'Validado': 'FFD9EAD3'}
    for r in range(2, dq.max_row + 1):
        c = dq.cell(r, 1); c.fill = PatternFill('solid', fgColor=tint.get(c.value, 'FFFFFFFF')); c.font = Font(bold=True)
        for j in range(1, dq.max_column + 1): dq.cell(r, j).alignment = Alignment(wrap_text=True, vertical='top')
    for col, w in zip('ABCDEFGH', [18, 15, 20, 22, 70, 9, 40, 55]): dq.column_dimensions[col].width = w
    dq.sheet_properties.tabColor = 'FFC55A11'
    wb.save(path)
