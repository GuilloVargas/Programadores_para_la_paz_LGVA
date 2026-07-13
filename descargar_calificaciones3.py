"""
Descargador de Calificaciones Moodle v3 — Programadores para la Paz
====================================================================
Uso:
    python descargar_calificaciones3.py --cookie "TU_SESSION" --id 8 --sesskey "3C2RFbwiSp" --carpeta califs_modulo4 --itemids 71 72 75 76 80 81 82 68

IDs módulos: M1=4, M2=5, M3=7, M4=8, M5=9, M6=10
Requisitos: pip install requests pandas openpyxl
"""

import requests, pandas as pd, time, os, argparse
from datetime import datetime

BASE_URL = "https://udecartagena.com"

GRUPOS = {
    16:497, 17:498, 18:499, 19:500, 20:501,
    21:502, 22:503, 23:504, 24:505, 25:506,
    26:507, 27:508, 28:509, 29:510, 30:511,
}

def get_session(cookie):
    s = requests.Session()
    s.cookies.set("MoodleSession", cookie, domain="udecartagena.com")
    s.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": BASE_URL,
        "Origin": BASE_URL,
    })
    return s

def cambiar_grupo(session, curso_id, group_id, sesskey):
    """Hace un POST al formulario de exportación seleccionando el grupo
       sin descargar — esto fuerza a Moodle a registrar el grupo en la sesión."""
    url = f"{BASE_URL}/grade/export/xls/index.php"
    data = {
        "id": str(curso_id),
        "group": str(group_id),
        "sesskey": sesskey,
        "mform_isexpanded_id_gradeitems": "1",
        "mform_isexpanded_id_options": "0",
    }
    session.post(url, data=data, timeout=30)
    time.sleep(2)

def descargar(session, curso_id, grupo_num, group_id, carpeta, sesskey, itemids):
    print(f"  G{grupo_num} (group_id={group_id})...", end=" ", flush=True)

    # Paso 1: GET para cargar la página con el grupo
    session.get(
        f"{BASE_URL}/grade/export/xls/index.php",
        params={"id": curso_id, "group": group_id},
        timeout=30
    )
    time.sleep(2)

    # Paso 2: POST simulando selección de grupo (sin descargar)
    cambiar_grupo(session, curso_id, group_id, sesskey)

    # Paso 3: POST de descarga
    url = f"{BASE_URL}/grade/export/xls/export.php"
    data = [
        ("mform_isexpanded_id_gradeitems", "1"),
        ("checkbox_controller1", "1"),
        ("mform_isexpanded_id_options", "0"),
        ("export_onlyactive", "1"),
        ("id", str(curso_id)),
        ("group", str(group_id)),
        ("sesskey", sesskey),
        ("_qf__grade_export_form", "1"),
    ]
    for iid in itemids:
        data.append((f"itemids[{iid}]", "0"))
        data.append((f"itemids[{iid}]", "1"))
    data += [
        ("export_feedback", "0"),
        ("display[real]", "0"),
        ("display[real]", "1"),
        ("display[percentage]", "0"),
        ("display[letter]", "0"),
        ("decimals", "2"),
        ("submitbutton", "Descargar"),
    ]

    r = session.post(url, data=data, timeout=60)

    if r.status_code != 200:
        print(f"ERROR {r.status_code}"); return None
    if "text/html" in r.headers.get("Content-Type",""):
        print("⚠️ Sesskey expirado o error"); return None

    fname = os.path.join(carpeta, f"Califs_G{grupo_num:02d}.xlsx")
    with open(fname, "wb") as f:
        f.write(r.content)

    try:
        df = pd.read_excel(fname)
        # Detectar columna de grupo
        gcol = None
        for c in ['grupo','grupo2','Grupo separados']:
            if c in df.columns:
                gcol = c; break
        if gcol:
            esperado = f"GRUPO_{grupo_num}"
            correcto = any(esperado in str(g) for g in df[gcol].unique())
            est_grupo = len(df[df[gcol].str.contains(f"GRUPO_{grupo_num}", na=False)]) if correcto else 0
            if correcto:
                print(f"✅ {est_grupo} estudiantes G{grupo_num}")
            else:
                grupos_vistos = list(df[gcol].unique())[:3]
                print(f"⚠️ Grupo incorrecto: {grupos_vistos}")
                return None
        else:
            print(f"✅ {len(df)} est, {len(df.columns)} cols")
    except Exception as e:
        print(f"✅ Guardado")
    return fname

def consolidar(carpeta):
    archivos = sorted([f for f in os.listdir(carpeta) if f.startswith("Califs_G") and f.endswith(".xlsx")])
    dfs = []
    for f in archivos:
        try:
            df = pd.read_excel(os.path.join(carpeta, f))
            grupo_label = f.replace("Califs_","").replace(".xlsx","")
            df.insert(0, "Grupo", grupo_label)
            dfs.append(df)
        except Exception as e:
            print(f"  Error en {f}: {e}")
    if dfs:
        out = os.path.join(carpeta, f"Califs_CONSOLIDADO_{datetime.now().strftime('%Y%m%d')}.xlsx")
        pd.concat(dfs, ignore_index=True).to_excel(out, index=False)
        total = sum(len(d) for d in dfs)
        print(f"\n📊 Consolidado: {total} filas → {out}")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--cookie",  required=True)
    p.add_argument("--id",      required=True, type=int)
    p.add_argument("--sesskey", required=True)
    p.add_argument("--carpeta", default="califs_moodle")
    p.add_argument("--itemids", nargs="+", type=int, default=[69,70,73,74,77,78,79,60])
    p.add_argument("--grupos",  nargs="+", type=int)
    args = p.parse_args()

    os.makedirs(args.carpeta, exist_ok=True)
    session = get_session(args.cookie)
    grupos = {g:gid for g,gid in GRUPOS.items() if not args.grupos or g in args.grupos}

    print(f"\n{'='*60}")
    print(f"Curso ID: {args.id} | Grupos: {len(grupos)} | itemids: {args.itemids}")
    print(f"{'='*60}\n")

    exitosos = []
    for g, gid in grupos.items():
        f = descargar(session, args.id, g, gid, args.carpeta, args.sesskey, args.itemids)
        if f: exitosos.append(f)
        time.sleep(5)

    print(f"\nDescargados: {len(exitosos)}/{len(grupos)}")
    if len(exitosos) > 1:
        consolidar(args.carpeta)
    print("Listo.")

if __name__ == "__main__":
    main()
