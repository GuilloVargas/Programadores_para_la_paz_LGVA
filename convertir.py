import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import sys
import os

# ── Leer argumento ────────────────────────────────────────────────────────────
if len(sys.argv) < 2:
    print("Uso: python convertir.py archivo.csv")
    sys.exit()

archivo_csv = sys.argv[1]

# ── Leer CSV ──────────────────────────────────────────────────────────────────
try:
    df = pd.read_csv(archivo_csv, encoding="utf-8-sig")
except:
    df = pd.read_csv(archivo_csv, encoding="latin-1")

print(f"Registros leidos: {len(df)}")

# ── Crear Excel ───────────────────────────────────────────────────────────────
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Logs"

# Titulo
ncols = len(df.columns)
ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=ncols)
ws["A1"].value = f"REGISTROS MOODLE - {os.path.basename(archivo_csv)} - {len(df)} registros"
ws["A1"].font = Font(name="Arial", bold=True, size=12, color="FFFFFF")
ws["A1"].fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
ws.row_dimensions[1].height = 25

# Encabezados
for ci, col in enumerate(df.columns, start=1):
    c = ws.cell(row=2, column=ci, value=col)
    c.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    c.fill = PatternFill(start_color="2E75B6", end_color="2E75B6", fill_type="solid")
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws.row_dimensions[2].height = 20

# Datos
for ri, row in enumerate(df.itertuples(index=False), start=3):
    color = "DEEAF1" if ri % 2 == 0 else "FFFFFF"
    for ci, val in enumerate(row, start=1):
        c = ws.cell(row=ri, column=ci, value=str(val) if str(val) != "nan" else "")
        c.font = Font(name="Arial", size=9)
        c.fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
        c.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[ri].height = 14

# Anchos de columna
anchos = [18, 28, 22, 45, 18, 28, 50, 10, 16]
for ci in range(1, ncols + 1):
    ancho = anchos[ci-1] if ci <= len(anchos) else 20
    ws.column_dimensions[get_column_letter(ci)].width = ancho

# Filtros y congelar
ws.auto_filter.ref = f"A2:{get_column_letter(ncols)}2"
ws.freeze_panes = "A3"

# Guardar
salida = archivo_csv.replace(".csv", ".xlsx")
wb.save(salida)
print(f"Listo: {salida}")
