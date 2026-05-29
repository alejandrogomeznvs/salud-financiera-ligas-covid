# Monitoreo de salud financiera de las ligas post-COVID

Análisis comparativo de la evolución financiera y operativa de las cuatro grandes ligas europeas de fútbol durante el periodo 2019/20–2024/25, con el impacto de la pandemia COVID-19 como eje central. El proyecto se desarrolla como pieza de portfolio orientada a una primera incorporación al mercado laboral como analista de datos, y aprovecha la combinación de formación en analítica de datos y en gestión deportiva.

## Alcance

Cuatro ligas (LaLiga, Premier League, Bundesliga, Serie A) a lo largo de seis temporadas (2019/20 a 2024/25), con cinco métricas: ingresos totales con desglose por stream (broadcast, comercial y taquilla), asistencia media y valor de plantilla. El engagement digital se descartó por la ausencia de una serie histórica fiable.

El dataset opera en dos niveles de granularidad: una capa de liga-temporada (24 filas) y una capa de club-temporada para los tres principales clubes por ingresos de cada liga (72 filas).

Los entregables previstos son cuatro: el análisis en notebooks, un dashboard interactivo en Streamlit, el dataset maestro procesado y la documentación del proyecto.

## Decisiones consolidadas

Idioma de los entregables: español. Profundidad analítica: descriptiva y comparativa, con posibilidad de incorporar un índice ligero de recuperación COVID; no se contempla modelado predictivo. Los datos se recogen mediante curación manual asistida, con cada cifra documentada en `docs/fuentes.md`; no se incluye ningún valor sin trazabilidad.

El panel de clubes está formado por los tres principales por ingresos de cada liga. En LaLiga: Real Madrid, FC Barcelona y Atlético de Madrid. En Premier League: Manchester City, Manchester United y Liverpool. En Bundesliga: Bayern Munich, Borussia Dortmund y RB Leipzig (este último se completa con cuentas anuales del club, dado que no figura en el Money League). En Serie A: Juventus, Inter de Milán y AC Milan.

La ocupación de estadios se calcula únicamente en la capa de clubes, donde la información de aforo está disponible a partir de Transfermarkt. A nivel de liga se utiliza la asistencia media como métrica principal.

## Origen de los datos

Los ingresos por liga, con su desglose por stream, proceden del Deloitte Annual Review of Football Finance. Se utilizan las ediciones 2021 a 2025, archivadas en `data/raw/deloitte_annual_review/`. Cada edición cubre la temporada concluida dos años antes.

Los ingresos por club proceden del Deloitte Football Money League, ediciones 2021 a 2026, extraídas de los correspondientes artículos publicados en Goal.com, Sportcal y City AM.

El informe UEFA European Club Finance and Investment Landscape (ECFIL) 2025, en `data/raw/uefa_ecfil/`, se utiliza como referencia comparativa pan-europea. Sus cifras coinciden con las de Deloitte para 2023/24 dentro de un margen del 3%, atribuible a diferencias de perímetro.

El valor de plantilla y las asistencias proceden de Transfermarkt. Dado que la web renderiza la información mediante JavaScript y no es accesible mediante un lector HTTP estático, la extracción se realizó utilizando un navegador con capacidad de ejecución de JavaScript (Claude in Chrome). Los totales por liga y los datos de los doce clubes del panel se extrajeron por este método.

## Stack tecnológico

Python con pandas y matplotlib para el análisis, plotly para los gráficos interactivos del dashboard, Streamlit para el dashboard, Jupyter para los notebooks, CSV como formato principal de datos, Git para control de versiones y black para formato de código. El entorno se reproduce mediante venv y `requirements.txt`.

## Estructura del repositorio

```
data/
  raw/         PDFs y descargas originales
  interim/     datos en formato tidy y esqueleto del master
  processed/   master final
docs/          fuentes y diccionario de variables
notebooks/     análisis paso a paso
src/data/      scripts reproducibles (esqueleto, master, validación)
dashboard/     Streamlit (Fase 5)
reports/figures/  gráficos exportados
```

## Fases

**Fase 0** — Configuración inicial. Estructura del repositorio y esqueleto reproducible del dataset. Completada.

**Fase 1** — Mapeo de fuentes. Identificación de los datos disponibles por métrica, liga y temporada. Completada; conclusiones en `docs/fuentes.md`.

**Fase 2** — Construcción del dataset. Recolección y normalización a EUR. Completada. A nivel de liga, el dataset alcanza cobertura 24 de 24 en ingresos totales, asistencia y valor de plantilla. A nivel de club, 58 de 72 en ingresos totales (las 14 celdas pendientes corresponden a casos documentados en `docs/fuentes.md`).

**Fase 3** — Análisis exploratorio (EDA). Estadísticos descriptivos, primeras visualizaciones y sanity checks. Notebook `03_eda.ipynb` preparado con estructura inicial.

**Fase 4** — Análisis comparativo del impacto COVID. Cuantificación de la caída por liga, perfil de recuperación, ratios financieros (peso de la taquilla, dependencia de la TV, recuperación del aforo).

**Fase 5** — Dashboard. Aplicación Streamlit con filtros por liga y temporada y los gráficos principales del análisis.

**Fase 6** — Documentación y cierre. README, capturas, despliegue del dashboard y enlace para CV y LinkedIn.

Estimación total: aproximadamente 10–16 sesiones, condicionada a la duración efectiva de la Fase 2.

## Riesgos y limitaciones

La temporada 2024/25 se encuentra en parte basada en proyecciones (la edición del Annual Review que la cubrirá íntegramente se publica en junio de 2026). Para esta temporada se utilizan Money League a nivel de club y UEFA a nivel pan-europeo; a nivel de liga es la pieza menos consolidada del dataset.

Las temporadas 2019/20 y 2020/21 presentan anomalías en asistencia y taquilla derivadas del cierre de los estadios. Estas cifras no se interpolan: constituyen precisamente el fenómeno que el proyecto analiza.

Los valores de Transfermarkt son estimaciones de mercado, no cifras contables. Se documentan como tales y se utilizan como métrica complementaria al ingreso.

Algunos desgloses de las temporadas afectadas por COVID se han obtenido por diferencia (total menos las partidas conocidas) en lugar de por lectura directa. Estos casos están identificados en el log.

## Convenciones de trabajo

Al inicio de cada sesión se revisan `PLAN_PROYECTO.md` y `docs/fuentes.md` para confirmar el estado del proyecto y la tarea siguiente. Las acciones de mayor impacto (recolección masiva de datos, modificaciones de schema, eliminación de archivos) requieren confirmación expresa antes de su ejecución.

Reglas operativas: ninguna cifra se introduce sin trazabilidad, ningún archivo se elimina sin aprobación, los datos en `data/raw/` se consideran inmutables.
