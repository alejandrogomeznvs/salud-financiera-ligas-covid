"""
Construye los dos master CSV (liga y club) uniendo los datos crudos con el
esqueleto y normalizando a EUR.

Salidas:
  data/processed/dataset_maestro_liga.csv  (4 ligas x 6 temporadas = 24 filas)
  data/processed/dataset_maestro_club.csv  (12 clubes x 6 temporadas = 72 filas)

Reglas:
  - Moneda canonica EUR (millones).
  - GBP -> EUR usando un diccionario de tipos de cambio por temporada.
  - Si no hay tipo de cambio para una temporada, el valor queda vacio.
  - Nada se inventa: si no hay dato en el raw, la celda queda vacia.

Uso: python src/data/build_master.py
"""
from pathlib import Path
import csv
from collections import defaultdict

REPO = Path(__file__).resolve().parents[2]
INTERIM = REPO / "data" / "interim"
PROCESSED = REPO / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)

# Tipos de cambio GBP -> EUR por temporada.
# 22/23 y 23/24 son IMPLICITOS de Deloitte (ARFF 2025 publica las cifras de
# Premier League en ambas monedas, asi que el ratio es exacto: ver notebook).
# 19/20, 20/21, 21/22 son medias anuales BCE redondeadas, aproximadas.
# 24/25 es tentativo (BCE 2024 prom.); se usa solo para la proyeccion de PL.
FX_GBP_EUR = {
    "2019/20": 1.130,
    "2020/21": 1.124,
    "2021/22": 1.173,
    "2022/23": 6963 / 6054,   # implicito Deloitte
    "2023/24": 7353 / 6315,   # implicito Deloitte
    "2024/25": 1.190,
}

METRICA_COL = {
    "ingresos_totales":   "ingresos_totales_eur_m",
    "ingresos_tv":        "ingresos_tv_eur_m",
    "ingresos_comercial": "ingresos_comercial_eur_m",
    "ingresos_taquilla":  "ingresos_taquilla_eur_m",
    "asistencia_media":   "asistencia_media",
    "valor_plantilla":    "valor_plantilla_eur_m",
}


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def to_eur(row):
    val = float(row["valor"])
    unidad = row["unidad"]
    if unidad in ("EUR_m", "espectadores"):
        return val
    if unidad == "GBP_m":
        fx = FX_GBP_EUR.get(row["temporada"])
        return round(val * fx, 1) if fx else None
    return None


def pivot_metrics(rows, group_keys):
    """rows en formato tidy -> ancho. group_keys: ('liga','temporada') o
    ('liga','club','temporada'). Devuelve dict {tuple_key: {metrica_col: valor}}.
    Prioriza EUR sobre GBP en caso de duplicados."""
    eur, gbp = {}, {}
    fuentes = defaultdict(set)
    for r in rows:
        key = tuple(r[k] for k in group_keys) + (r["metrica"],)
        v = to_eur(r)
        fuentes[tuple(r[k] for k in group_keys)].add(r["fuente"].split(" (")[0])
        if r["unidad"] in ("EUR_m", "espectadores"):
            eur[key] = v
        elif r["unidad"] == "GBP_m":
            gbp.setdefault(key, v)
    # Volcar GBP convertido si no hay EUR
    for k, v in gbp.items():
        if v is not None and k not in eur:
            eur[k] = v
    # Pivotar
    out = defaultdict(dict)
    for key, val in eur.items():
        if val is None:
            continue
        group_key = key[:-1]
        metrica = key[-1]
        col = METRICA_COL.get(metrica)
        if col:
            out[group_key][col] = val
    return out, fuentes


def build_liga():
    raw = load(INTERIM / "financials_liga_raw.csv")
    pivot, fuentes = pivot_metrics(raw, ("liga", "temporada"))
    skel = load(INTERIM / "skeleton_liga_temporada.csv")
    cols = ["liga","pais","temporada","temporada_inicio_anio","fase_covid",
            "ingresos_totales_eur_m","ingresos_tv_eur_m","ingresos_comercial_eur_m",
            "ingresos_taquilla_eur_m","asistencia_media","valor_plantilla_eur_m",
            "fuentes"]
    out_path = PROCESSED / "dataset_maestro_liga.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for s in skel:
            row = {c: "" for c in cols}
            row.update({k: s[k] for k in ("liga","pais","temporada","temporada_inicio_anio","fase_covid")})
            key = (s["liga"], s["temporada"])
            row.update(pivot.get(key, {}))
            row["fuentes"] = "; ".join(sorted(fuentes.get(key, set())))
            w.writerow(row)
    return out_path


def load_aforos():
    """Devuelve {(liga, club): aforo_estadio_int}."""
    rows = load(INTERIM / "aforos_clubes.csv")
    return {(r["liga"], r["club"]): int(r["aforo_estadio"]) for r in rows}


def build_club():
    raw = load(INTERIM / "financials_club_raw.csv")
    pivot, fuentes = pivot_metrics(raw, ("liga", "club", "temporada"))
    aforos = load_aforos()
    skel = load(INTERIM / "skeleton_club_temporada.csv")
    cols = ["liga","club","temporada","temporada_inicio_anio","fase_covid",
            "ingresos_totales_eur_m","asistencia_media","aforo_estadio","ocupacion_pct",
            "valor_plantilla_eur_m","fuentes"]
    out_path = PROCESSED / "dataset_maestro_club.csv"
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for s in skel:
            row = {c: "" for c in cols}
            row.update({k: s[k] for k in ("liga","club","temporada","temporada_inicio_anio","fase_covid")})
            key = (s["liga"], s["club"], s["temporada"])
            row.update(pivot.get(key, {}))
            # Aforo (constante por club) y ocupación derivada
            afo = aforos.get((s["liga"], s["club"]))
            if afo:
                row["aforo_estadio"] = afo
                try:
                    asi = float(row["asistencia_media"]) if row["asistencia_media"] != "" else None
                    if asi is not None and afo:
                        row["ocupacion_pct"] = round(asi / afo * 100, 1)
                except (ValueError, ZeroDivisionError):
                    pass
            row["fuentes"] = "; ".join(sorted(fuentes.get(key, set())))
            w.writerow(row)
    return out_path


def main():
    p_l = build_liga()
    p_c = build_club()
    print(f"Liga:  {p_l}")
    print(f"Club:  {p_c}")
    # Resumen
    import csv as _csv
    for label, p in [("liga", p_l), ("club", p_c)]:
        rows = list(_csv.DictReader(open(p)))
        cols = [c for c in rows[0].keys() if c.endswith("_eur_m") or c == "asistencia_media"]
        print(f"\n{label} ({len(rows)} filas) — celdas con dato:")
        for c in cols:
            n = sum(1 for r in rows if r[c])
            print(f"  {c:30} {n}/{len(rows)}")


if __name__ == "__main__":
    main()
