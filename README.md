# Salud financiera de las grandes ligas europeas post-COVID

Análisis comparativo de la evolución financiera y operativa de las cuatro grandes ligas europeas de fútbol (LaLiga, Premier League, Bundesliga y Serie A) durante el periodo 2019/20–2024/25, con el impacto de la pandemia COVID-19 como eje central.

**[Ver dashboard en vivo](https://salud-financiera-ligas-covid-ggjzga7j7us4fgpvjaxtqo.streamlit.app/)**

---

## Qué analiza este proyecto

- **Evolución de ingresos** por liga a lo largo de seis temporadas
- **Impacto COVID-19**: cuantificación de la caída y velocidad de recuperación mediante el Índice de Recuperación COVID (IRC)
- **Estructura de ingresos**: peso de TV, comercial y taquilla por liga
- **Panel de clubes**: los 12 principales clubes europeos por ingresos, comparables entre ligas

## Dashboard interactivo

Construido con Streamlit y Plotly. Incluye filtros por liga y temporada, y permite comparar cualquier combinación de clubes de distintas ligas.

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://salud-financiera-ligas-covid-ggjzga7j7us4fgpvjaxtqo.streamlit.app/)

## Estructura del repositorio

```
data/
  raw/          PDFs y fuentes originales (inmutables)
  processed/    Dataset maestro en CSV (liga y club)
docs/           Diccionario de variables y trazabilidad de fuentes
notebooks/
  01_exploracion_fuentes.ipynb
  02_construccion_dataset.ipynb
  03_eda.ipynb
  04_analisis_covid.ipynb
dashboard/
  app.py        Aplicación Streamlit
reports/
  figures/      Gráficos exportados desde los notebooks
```

## Datos

| Métrica | Fuente | Cobertura |
|---|---|---|
| Ingresos por liga (total y desglose) | Deloitte Annual Review of Football Finance 2021–2025 | 24/24 liga-temporada |
| Ingresos por club | Deloitte Football Money League 2021–2026 | 58/72 club-temporada |
| Referencia pan-europea | UEFA ECFIL 2025 | Comparativo |
| Asistencia y valor de plantilla | Transfermarkt | 24/24 liga · 72/72 club |

Cada cifra está documentada con su fuente en `docs/fuentes.md`. No se incluye ningún valor sin trazabilidad.

## Hallazgos principales

- La **Premier League** es la liga con mayor crecimiento desde el COVID: sus ingresos han superado en más de un 50% el nivel de 2019/20.
- La **Serie A** fue la más afectada en el pico del COVID (2020/21) en términos relativos de ingresos.
- Todas las ligas recuperaron el nivel pre-COVID entre 2021/22 y 2022/23.
- Los **derechos televisivos** actuaron como red de seguridad: los ingresos cayeron de media un ~5%, mientras la asistencia lo hizo un ~88%.

## Ejecución en local

```bash
# Clonar el repositorio
git clone https://github.com/alejandrogomeznvs/salud-financiera-ligas-covid.git
cd salud-financiera-ligas-covid

# Crear entorno virtual e instalar dependencias
python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Lanzar el dashboard
streamlit run dashboard/app.py
```

## Stack tecnológico

`Python` · `pandas` · `Plotly` · `Streamlit` · `Jupyter`

---

*Proyecto de portfolio — Alejandro Gómez Navas*
