"""
Descargador de logs Moodle — Programadores de Paz G16-G30
==========================================================
Uso:
    python descargar_logs_moodle.py --cookie "TU_MOODLE_SESSION" --carpeta logs_modulo3

Requisitos:
    pip install requests pandas
"""

import requests
import pandas as pd
import time
import os
import argparse
from datetime import datetime

# ─── CONFIGURACIÓN ────────────────────────────────────────────────────────────
BASE_URL   = "https://udecartagena.com"
COURSE_ID  = 7        # Módulo 1=4, Módulo 2=5, Módulo 3=7, Módulo 4=8, Módulo 5=9

# Group IDs reales extraídos de Moodle (iguales para todos los módulos)
GRUPOS = {
    16: 497,
    17: 498,
    18: 499,
    19: 500,
    20: 501,
    21: 502,
    22: 503,
    23: 504,
    24: 505,
    25: 506,
    26: 507,
    27: 508,
    28: 509,
    29: 510,
    30: 511,
}
# ─────────────────────────────────────────────────────────────────────────────

def get_session(cookie_value: str) -> requests.Session:
    s = requests.Session()
    s.cookies.set("MoodleSession", cookie_value, domain="udecartagena.com")
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": BASE_URL,
    })
    return s


def descargar_csv_grupo(session: requests.Session, grupo: int, group_id: int, carpeta: str) -> str:
    url = f"{BASE_URL}/report/log/index.php"
    params = {
        "chooselog":  1,
        "showusers":  0,
        "showcourses":0,
        "id":         COURSE_ID,
        "group":      group_id,
        "user":       "",
        "date":       "",
        "modid":      "",
        "modaction":  "",
        "origin":     "",
        "edulevel":   -1,
        "logreader":  "logstore_standard",
        "download":   "csv",
    }

    print(f"  Descargando G{grupo} (group_id={group_id})...", end=" ", flush=True)
    r = session.get(url, params=params, timeout=60)

    if r.status_code != 200:
        print(f"ERROR HTTP {r.status_code}")
        return None

    content_type = r.headers.get("Content-Type", "")
    if "text/html" in content_type:
        print("⚠️  Respuesta HTML — sesión expirada")
        return None

    filename = os.path.join(carpeta, f"Logs_G{grupo:02d}_ProgramadoresPaz.csv")
    with open(filename, "wb") as f:
        f.write(r.content)

    try:
        df = pd.read_csv(filename, encoding="utf-8-sig")
        print(f"✅  {len(df)} registros → {filename}")
    except Exception:
        print(f"✅  Guardado")

    return filename


def consolidar_csvs(carpeta: str) -> str:
    archivos = [f for f in os.listdir(carpeta) if f.endswith(".csv") and f.startswith("Logs_G")]
    if not archivos:
        return None

    dfs = []
    for f in sorted(archivos):
        try:
            df = pd.read_csv(os.path.join(carpeta, f), encoding="utf-8-sig")
            grupo = f.split("_")[1]
            df.insert(0, "Grupo", grupo)
            dfs.append(df)
        except Exception as e:
            print(f"  Error leyendo {f}: {e}")

    consolidado = pd.concat(dfs, ignore_index=True)
    fecha = datetime.now().strftime("%Y%m%d")
    out = os.path.join(carpeta, f"Logs_CONSOLIDADO_G16_G30_{fecha}.csv")
    consolidado.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n📊 Consolidado: {len(consolidado)} registros → {out}")
    return out


def main():
    parser = argparse.ArgumentParser(description="Descarga logs Moodle G16-G30")
    parser.add_argument("--cookie",  required=True, help="Valor de MoodleSession")
    parser.add_argument("--carpeta", default="logs_moodle", help="Carpeta de salida")
    parser.add_argument("--grupos",  nargs="+", type=int, help="Solo estos grupos (ej: --grupos 16 17)")
    parser.add_argument("--id",      type=int, help="COURSE_ID del módulo (sobreescribe el del script)")
    args = parser.parse_args()

    global COURSE_ID
    if args.id:
        COURSE_ID = args.id

    os.makedirs(args.carpeta, exist_ok=True)
    session = get_session(args.cookie)

    grupos_a_descargar = {g: gid for g, gid in GRUPOS.items()
                          if not args.grupos or g in args.grupos}

    print(f"\n{'='*60}")
    print(f"Descargando logs de {len(grupos_a_descargar)} grupos")
    print(f"Curso ID: {COURSE_ID} | Carpeta: {args.carpeta}")
    print(f"{'='*60}\n")

    exitosos = []
    for grupo, group_id in grupos_a_descargar.items():
        archivo = descargar_csv_grupo(session, grupo, group_id, args.carpeta)
        if archivo:
            exitosos.append(archivo)
        time.sleep(4)

    print(f"\n{'='*60}")
    print(f"Descargados: {len(exitosos)}/{len(grupos_a_descargar)} grupos")

    if len(exitosos) > 1:
        consolidar_csvs(args.carpeta)

    print("Listo.")


if __name__ == "__main__":
    main()
