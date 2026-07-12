"""
Descargador de Calificaciones Moodle — Programadores para la Paz G16-G30
=========================================================================
Uso:
    python descargar_calificaciones.py --cookie "TU_MOODLE_SESSION" --id 7 --carpeta califs_modulo3

IDs de módulos:
    Módulo 1 = 4
    Módulo 2 = 5
    Módulo 3 = 7
    Módulo 4 = 8
    Módulo 5 = 9
    Módulo 6 = 10

Group IDs (iguales para todos los módulos):
    G16=497, G17=498, G18=499, G19=500, G20=501, G21=502, G22=503,
    G23=504, G24=505, G25=506, G26=507, G27=508, G28=509, G29=510, G30=511

Requisitos:
    pip install requests pandas openpyxl
"""

import requests
import pandas as pd
import time
import os
import argparse
from datetime import datetime
from io import StringIO

BASE_URL = "https://udecartagena.com"

GRUPOS = {
    16: 497, 17: 498, 18: 499, 19: 500, 20: 501,
    21: 502, 22: 503, 23: 504, 24: 505, 25: 506,
    26: 507, 27: 508, 28: 509, 29: 510, 30: 511,
}


def get_session(cookie_value):
    s = requests.Session()
    s.cookies.set("MoodleSession", cookie_value, domain="udecartagena.com")
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": BASE_URL,
    })
    return s


def get_sesskey(session, course_id):
    """Obtiene el sesskey necesario para exportar calificaciones."""
    r = session.get(f"{BASE_URL}/grade/export/xls/index.php", params={"id": course_id})
    # Buscar sesskey en el HTML
    import re
    match = re.search(r'"sesskey":"([^"]+)"', r.text)
    if match:
        return match.group(1)
    match = re.search(r'sesskey=([a-zA-Z0-9]+)', r.text)
    if match:
        return match.group(1)
    return None


def descargar_calificaciones_grupo(session, curso_id, grupo_num, group_id, carpeta, sesskey):
    """Descarga calificaciones de un grupo en CSV."""
    print(f"  G{grupo_num} (group_id={group_id})...", end=" ", flush=True)

    # URL de exportación CSV de Moodle
    url = f"{BASE_URL}/grade/export/txt/export.php"
    
    data = {
        "id": curso_id,
        "group": group_id,
        "sesskey": sesskey,
        "separator": "comma",
        "itemids": "",
        "export_feedback": 0,
        "export_onlyactive": 0,
        "display": "download",
        "submit": "Descargar",
    }

    r = session.post(url, data=data, timeout=60)

    if r.status_code != 200:
        print(f"ERROR HTTP {r.status_code}")
        return None

    content_type = r.headers.get("Content-Type", "")
    if "text/html" in content_type:
        print("⚠️  Respuesta HTML — sesión expirada o error")
        return None

    filename = os.path.join(carpeta, f"Califs_G{grupo_num:02d}_ProgramadoresPaz.csv")
    with open(filename, "wb") as f:
        f.write(r.content)

    try:
        df = pd.read_csv(filename, encoding="utf-8-sig")
        print(f"✅  {len(df)} estudiantes → {filename}")
    except Exception:
        try:
            df = pd.read_csv(filename, encoding="latin-1")
            print(f"✅  {len(df)} estudiantes → {filename}")
        except Exception:
            print(f"✅  Guardado (no se pudo leer)")

    return filename


def consolidar_calificaciones(carpeta):
    """Combina todos los CSV de calificaciones en uno solo."""
    archivos = [f for f in os.listdir(carpeta)
                if f.endswith(".csv") and f.startswith("Califs_G")]
    if not archivos:
        return None

    dfs = []
    for f in sorted(archivos):
        try:
            try:
                df = pd.read_csv(os.path.join(carpeta, f), encoding="utf-8-sig")
            except Exception:
                df = pd.read_csv(os.path.join(carpeta, f), encoding="latin-1")
            grupo = f.split("_")[1]
            df.insert(0, "Grupo", grupo)
            dfs.append(df)
        except Exception as e:
            print(f"  Error leyendo {f}: {e}")

    consolidado = pd.concat(dfs, ignore_index=True)
    fecha = datetime.now().strftime("%Y%m%d")
    out = os.path.join(carpeta, f"Califs_CONSOLIDADO_G16_G30_{fecha}.csv")
    consolidado.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n📊 Consolidado: {len(consolidado)} filas → {out}")
    return out


def main():
    parser = argparse.ArgumentParser(description="Descarga calificaciones Moodle G16-G30")
    parser.add_argument("--cookie",  required=True, help="Valor de MoodleSession")
    parser.add_argument("--id",      required=True, type=int, help="COURSE_ID del módulo (4-10)")
    parser.add_argument("--carpeta", default="califs_moodle", help="Carpeta de salida")
    parser.add_argument("--grupos",  nargs="+", type=int, help="Solo estos grupos (ej: --grupos 16 17)")
    args = parser.parse_args()

    os.makedirs(args.carpeta, exist_ok=True)
    session = get_session(args.cookie)

    print(f"Obteniendo sesskey...")
    sesskey = get_sesskey(session, args.id)
    if not sesskey:
        print("⚠️  No se pudo obtener sesskey automáticamente.")
        print("    Abre Moodle, ve a Calificaciones → Exportar, copia el sesskey de la URL y pégalo aquí:")
        sesskey = input("sesskey: ").strip()

    print(f"sesskey: {sesskey[:10]}...")

    grupos_a_descargar = {g: gid for g, gid in GRUPOS.items()
                          if not args.grupos or g in args.grupos}

    print(f"\n{'='*60}")
    print(f"Descargando calificaciones de {len(grupos_a_descargar)} grupos")
    print(f"Curso ID: {args.id} | Carpeta: {args.carpeta}")
    print(f"{'='*60}\n")

    exitosos = []
    for grupo, group_id in grupos_a_descargar.items():
        archivo = descargar_calificaciones_grupo(
            session, args.id, grupo, group_id, args.carpeta, sesskey)
        if archivo:
            exitosos.append(archivo)
        time.sleep(3)

    print(f"\n{'='*60}")
    print(f"Descargados: {len(exitosos)}/{len(grupos_a_descargar)} grupos")

    if len(exitosos) > 1:
        consolidar_calificaciones(args.carpeta)

    print("Listo.")


if __name__ == "__main__":
    main()
