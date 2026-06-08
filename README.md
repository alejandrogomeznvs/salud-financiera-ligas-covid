# Salud financiera de las grandes ligas europeas post-COVID

¿Cuánto dinero perdieron LaLiga, Premier League, Bundesliga y Serie A con el COVID? ¿Cuánto tardaron en recuperarse? Este proyecto analiza seis temporadas (2019/20–2024/25) para responder esas preguntas con datos reales.

**[Ver dashboard](https://salud-financiera-ligas-covid-ggjzga7j7us4fgpvjaxtqo.streamlit.app/)**

---

## Qué incluye

- Evolución de ingresos por liga temporada a temporada
- Índice de Recuperación COVID (IRC): cuándo y cómo volvió cada liga a su nivel pre-pandemia
- Cómo se reparten los ingresos entre TV, patrocinios y taquilla
- Los 12 principales clubes europeos, comparables entre ligas

## Dashboard

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://salud-financiera-ligas-covid-ggjzga7j7us4fgpvjaxtqo.streamlit.app/)

Hecho con Streamlit y Plotly. Filtros por liga y temporada, y comparativa libre de clubes entre competiciones.

## Estructura

```
data/
  raw/          Fuentes originales (PDFs Deloitte, UEFA)
  processed/    CSVs listos para analizar
docs/           Diccionario de variables y origen de cada dato
notebooks/
  01_exploracion_fuentes.ipynb
  02_construccion_dataset.ipynb
  03_eda.ipynb
  04_analisis_covid.ipynb
dashboard/
  app.py
reports/
  figures/
```

## Datos

| Métrica | Fuente | Cobertura |
|---|---|---|
| Ingresos por liga | Deloitte Annual Review of Football Finance 2021–2025 | 24/24 |
| Ingresos por club | Deloitte Football Money League 2021–2026 | 58/72 |
| Referencia europea | UEFA ECFIL 2025 | — |
| Asistencia y valor de plantilla | Transfermarkt | 24/24 liga · 72/72 club |

Todas las cifras tienen fuente documentada en `docs/fuentes.md`.

## Lo más llamativo

- La Premier League ha crecido más de un 50% respecto a 2019/20. La brecha con el resto sigue aumentando.
- La Serie A fue la liga más afectada en el pico del COVID en términos de ingresos.
- Los derechos de TV salvaron las cuentas: los ingresos cayeron de media un ~5%, pero la asistencia lo hizo un ~88%.
- Todas las ligas recuperaron el nivel pre-COVID antes de la temporada 2022/23.

## Ejecutar en local

```bash
git clone https://github.com/alejandrogomeznvs/salud-financiera-ligas-covid.git
cd salud-financiera-ligas-covid

python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate
pip install -r requirements.txt

streamlit run dashboard/app.py
```

## Stack

`Python` · `pandas` · `Plotly` · `Streamlit` · `Jupyter`

---

*Alejandro Gómez Navas*
