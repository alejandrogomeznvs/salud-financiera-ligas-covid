"""
Genera el esqueleto del dataset maestro para el proyecto
'Monitoreo de Salud Financiera de Ligas Deportivas Post-COVID'.

Crea dos CSV con TODAS las combinaciones de filas y las columnas de
metricas vacias (listas para rellenar con cifras citadas en la Fase 2).

Salidas:
- data/interim/skeleton_liga_temporada.csv   (grano: liga x temporada, 24 filas)
- data/interim/skeleton_club_temporada.csv   (grano: club x temporada, 72 filas)

Regla del proyecto: NO se inventan datos. Todas las celdas de metricas
quedan vacias; se rellenaran una a una con su fuente.

Uso:
    python src/data/build_skeleton.py
"""
from pathlib import Path
import csv

# Raiz del repositorio (este archivo esta en src/data/)
REPO = Path(__file__).resolve().parents[2]
OUT_DIR = REPO / "data" / "interim"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# --- Configuracion del panel ---
LIGAS = {
    "LaLiga": "Espana",
    "Premier League": "Inglaterra",
    "Bundesliga": "Alemania",
    "Serie A": "Italia",
}

TEMPORADAS = ["2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25"]

FASE_COVID = {
    "2019/20": "Impacto inicial",
    "2020/21": "Durante",
    "2021/22": "Reapertura gradual",
    "2022/23": "Recuperacion",
    "2023/24": "Recuperacion",
    "2024/25": "Post / nuevo record",
}

# Panel top 3 por ingresos y por liga (decision de Fase 2, 2026-05-20).
# 11 de 12 clubes estan en Deloitte Money League; RB Leipzig se completa con cuentas de club.
CLUBES_PANEL = {
    "LaLiga": ["Real Madrid", "FC Barcelona", "Atletico de Madrid"],
    "Premier League": ["Manchester City", "Manchester United", "Liverpool"],
    "Bundesliga": ["Bayern Munich", "Borussia Dortmund", "RB Leipzig"],
    "Serie A": ["Juventus", "Inter de Milan", "AC Milan"],
}


def anio_inicio(temporada: str) -> int:
    return int(temporada.split("/")[0])


def build_liga_temporada():
    cols = [
        "liga", "pais", "temporada", "temporada_inicio_anio", "fase_covid",
        "ingresos_totales_eur_m", "ingresos_tv_eur_m", "ingresos_comercial_eur_m",
        "ingresos_taquilla_eur_m", "ingresos_otros_eur_m",
        "asistencia_media", "valor_plantilla_eur_m",
        "fuente_ingresos", "fuente_asistencia", "fuente_valor_plantilla", "notas",
    ]
    rows = []
    for liga, pais in LIGAS.items():
        for temp in TEMPORADAS:
            row = {c: "" for c in cols}
            row.update({
                "liga": liga,
                "pais": pais,
                "temporada": temp,
                "temporada_inicio_anio": anio_inicio(temp),
                "fase_covid": FASE_COVID[temp],
            })
            rows.append(row)
    return cols, rows


def build_club_temporada():
    cols = [
        "liga", "club", "temporada", "temporada_inicio_anio", "fase_covid",
        "ingresos_totales_eur_m", "ingresos_tv_eur_m", "ingresos_comercial_eur_m",
        "ingresos_taquilla_eur_m",
        "asistencia_media", "aforo_estadio", "ocupacion_pct", "valor_plantilla_eur_m",
        "fuente_ingresos", "fuente_asistencia", "notas",
    ]
    rows = []
    for liga, clubes in CLUBES_PANEL.items():
        for club in clubes:
            for temp in TEMPORADAS:
                row = {c: "" for c in cols}
                row.update({
                    "liga": liga,
                    "club": club,
                    "temporada": temp,
                    "temporada_inicio_anio": anio_inicio(temp),
                    "fase_covid": FASE_COVID[temp],
                })
                rows.append(row)
    return cols, rows


def write_csv(path: Path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=cols)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)


def main():
    cols_l, rows_l = build_liga_temporada()
    n_l = write_csv(OUT_DIR / "skeleton_liga_temporada.csv", cols_l, rows_l)

    cols_c, rows_c = build_club_temporada()
    n_c = write_csv(OUT_DIR / "skeleton_club_temporada.csv", cols_c, rows_c)

    print(f"OK liga_temporada: {n_l} filas, {len(cols_l)} columnas")
    print(f"OK club_temporada: {n_c} filas, {len(cols_c)} columnas")
    print(f"Salida en: {OUT_DIR}")


if __name__ == "__main__":
    main()
