"""
Descargador de logs Moodle — Programadores de Paz G16-G30
==========================================================
Uso:
    python descargar_logs_moodle.py --cookie "TU_MOODLE_SESSION"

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
COURSE_ID  = 7       # id= en la URL
GRUPOS = {
    16: 497,   # Ajusta estos IDs de grupo según Moodle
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
    """Descarga el CSV de logs para un grupo y lo guarda en 'carpeta'."""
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
        "download":   "csv",    # fuerza descarga en CSV
    }

    print(f"  Descargando G{grupo} (group_id={group_id})...", end=" ", flush=True)
    r = session.get(url, params=params, timeout=60)

    if r.status_code != 200:
        print(f"ERROR HTTP {r.status_code}")
        return None

    # Verificar que la respuesta es CSV y no una página de login
    content_type = r.headers.get("Content-Type", "")
    if "text/html" in content_type:
        print("⚠️  Respuesta HTML — sesión expirada o grupo_id incorrecto")
        return None

    filename = os.path.join(carpeta, f"Logs_G{grupo:02d}_ProgramadoresPaz.csv")
    with open(filename, "wb") as f:
        f.write(r.content)

    # Contar registros
    try:
        df = pd.read_csv(filename, encoding="utf-8-sig")
        print(f"✅  {len(df)} registros → {filename}")
    except Exception:
        print(f"✅  Guardado (no se pudo contar filas)")

    return filename


def verificar_group_ids(session: requests.Session):
    """
    Si no conoces los group_id de Moodle, usa esta función para
    obtenerlos desde la página del curso.
    Imprime una lista de grupos disponibles.
    """
    url = f"{BASE_URL}/report/log/index.php"
    params = {"id": COURSE_ID, "chooselog": 0}
    r = session.get(url, params=params, timeout=30)
    if "login" in r.url.lower():
        print("❌ No autenticado — verifica tu MoodleSession")
        return

    # Buscar opciones del select de grupos
    from html.parser import HTMLParser
    class GrupoParser(HTMLParser):
        def __init__(self):
            super().__init__()
            self.in_select = False
            self.grupos = []
        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            if tag == "select" and attrs.get("name") == "group":
                self.in_select = True
            if self.in_select and tag == "option":
                val = attrs.get("value", "")
                if val and val != "0":
                    self.grupos.append(val)
        def handle_endtag(self, tag):
            if tag == "select":
                self.in_select = False
        def handle_data(self, data):
            if self.in_select and self.grupos:
                pass  # podrías capturar el nombre del grupo aquí

    parser = GrupoParser()
    parser.feed(r.text)
    if parser.grupos:
        print("Group IDs encontrados en Moodle:", parser.grupos)
    else:
        print("No se encontraron grupos — verifica que el id del curso es correcto")


def consolidar_csvs(carpeta: str) -> str:
    """Combina todos los CSV individuales en uno solo."""
    archivos = [f for f in os.listdir(carpeta) if f.endswith(".csv") and f.startswith("Logs_G")]
    if not archivos:
        return None

    dfs = []
    for f in sorted(archivos):
        try:
            df = pd.read_csv(os.path.join(carpeta, f), encoding="utf-8-sig")
            grupo = f.split("_")[1]  # "G16"
            df.insert(0, "Grupo", grupo)
            dfs.append(df)
        except Exception as e:
            print(f"  Error leyendo {f}: {e}")

    consolidado = pd.concat(dfs, ignore_index=True)
    fecha = datetime.now().strftime("%Y%m%d")
    out = os.path.join(carpeta, f"Logs_CONSOLIDADO_G16_G30_{fecha}.csv")
    consolidado.to_csv(out, index=False, encoding="utf-8-sig")
    print(f"\n📊 Consolidado: {len(consolidado)} registros totales → {out}")
    return out


def main():
    parser = argparse.ArgumentParser(description="Descarga logs Moodle G16-G30")
    parser.add_argument("--cookie",    required=True, help="Valor de MoodleSession (de las cookies del navegador)")
    parser.add_argument("--carpeta",   default="logs_moodle",  help="Carpeta de salida (default: logs_moodle)")
    parser.add_argument("--verificar", action="store_true", help="Solo verificar group_ids disponibles")
    parser.add_argument("--grupos",    nargs="+", type=int,    help="Solo descargar estos grupos (ej: --grupos 16 17 18)")
    args = parser.parse_args()

    os.makedirs(args.carpeta, exist_ok=True)
    session = get_session(args.cookie)

    if args.verificar:
        print("Verificando group_ids disponibles en Moodle...")
        verificar_group_ids(session)
        return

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
        time.sleep(1.5)  # pausa entre peticiones para no saturar el servidor

    print(f"\n{'='*60}")
    print(f"Descargados: {len(exitosos)}/{len(grupos_a_descargar)} grupos")

    if len(exitosos) > 1:
        consolidar_csvs(args.carpeta)

    print("Listo.")


if __name__ == "__main__":
    main()
