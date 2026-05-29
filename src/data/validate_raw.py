"""
Validacion de los datos financieros recogidos (Fase 2).

Comprueba:
  1. Consistencia: ingresos_tv + ingresos_comercial + ingresos_taquilla ~= ingresos_totales
     (dentro de la misma moneda/unidad, tolerancia de redondeo).
  2. Cobertura de ingresos_totales por liga x temporada (liga-nivel).
  3. Cobertura a nivel club.

No modifica datos; solo informa. Uso: python src/data/validate_raw.py
"""
from pathlib import Path
import csv
from collections import defaultdict

REPO = Path(__file__).resolve().parents[2]
LIGA = REPO / "data" / "interim" / "financials_liga_raw.csv"
CLUB = REPO / "data" / "interim" / "financials_club_raw.csv"

TEMPORADAS = ["2019/20", "2020/21", "2021/22", "2022/23", "2023/24", "2024/25"]
LIGAS = ["Premier League", "Bundesliga", "LaLiga", "Serie A"]


def load(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    rows = load(LIGA)

    # Indexar por (liga, temporada, unidad, metrica) -> valor
    idx = {}
    for r in rows:
        idx[(r["liga"], r["temporada"], r["unidad"], r["metrica"])] = float(r["valor"])

    print("=== 1. Consistencia splits vs total (misma unidad) ===")
    checked = 0
    for (liga, temp, unidad, met), val in list(idx.items()):
        if met != "ingresos_totales":
            continue
        tv = idx.get((liga, temp, unidad, "ingresos_tv"))
        com = idx.get((liga, temp, unidad, "ingresos_comercial"))
        taq = idx.get((liga, temp, unidad, "ingresos_taquilla"))
        if None in (tv, com, taq):
            continue
        checked += 1
        suma = tv + com + taq
        diff = suma - val
        flag = "OK" if abs(diff) <= max(2.0, 0.01 * val) else "REVISAR"
        print(f"  [{flag}] {liga:15} {temp} ({unidad}): {tv:.0f}+{com:.0f}+{taq:.0f}={suma:.0f} vs total {val:.0f} (dif {diff:+.0f})")
    print(f"  -> {checked} temporadas con desglose completo verificadas\n")

    print("=== 2. Cobertura de ingresos_totales por liga x temporada ===")
    have = set()
    for r in rows:
        if r["metrica"] == "ingresos_totales":
            have.add((r["liga"], r["temporada"]))
    header = "  " + " " * 16 + "".join(f"{t:>9}" for t in TEMPORADAS)
    print(header)
    for liga in LIGAS:
        cells = "".join(f"{('  SI' if (liga,t) in have else '  --'):>9}" for t in TEMPORADAS)
        print(f"  {liga:16}{cells}")
    print()

    print("=== 3. Cobertura nivel club (ingresos_totales) ===")
    crows = load(CLUB)
    cov = defaultdict(set)
    for r in crows:
        if r["metrica"] == "ingresos_totales":
            cov[r["liga"]].add((r["club"], r["temporada"]))
    for liga in LIGAS:
        n = len(cov.get(liga, set()))
        print(f"  {liga:16}: {n} celdas club-temporada con dato")
    print()
    print("  (Recordatorio: faltan temporadas 2019/20-2023/24 a nivel club -> web tras reinicio)")


if __name__ == "__main__":
    main()
