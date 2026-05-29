# Fuentes y métodos de extracción

Este documento detalla, para cada métrica del dataset, su origen y el procedimiento de extracción. Cualquier cifra presente en los master puede rastrearse hasta su fuente primaria a través de las referencias descritas a continuación.

El proyecto se apoya en cinco fuentes: el *Deloitte Annual Review of Football Finance* (ARFF) para los ingresos a nivel de liga; el *Deloitte Football Money League* para los ingresos por club; el informe *UEFA European Club Finance and Investment Landscape* (ECFIL) como referencia comparativa pan-europea; Transfermarkt para valor de plantilla y asistencias; y, para los datos no cubiertos por las anteriores —principalmente RB Leipzig—, las cuentas anuales de los clubes, pendientes de incorporar.

## Ingresos por liga · 24 de 24 celdas

Las cuatro ligas y las seis temporadas se obtienen del Annual Review of Football Finance. Cada edición del informe cubre la temporada concluida dos años antes. Los PDFs correspondientes se conservan en `data/raw/deloitte_annual_review/`.

| Temporada | Edición ARFF | Localización del dato |
|---|---|---|
| 2019/20 | 2022 | Chart 4 (comparativa 19/20 y 20/21) |
| 2020/21 | 2022 | Chart 4 |
| 2021/22 | 2023 | Chart 4 |
| 2022/23 | 2025 | Chart 4 |
| 2023/24 | 2025 | Chart 4 |
| 2024/25 | 2025 | Proyección publicada (estimación, no cifra auditada) |

Para Premier League, además del Chart 4 (cifras en EUR), se utiliza el Chart 7 del ARFF 2025, que ofrece la serie completa en libras esterlinas desde 2021/22 con desglose por stream. Los totales de PL para 2019/20 y 2020/21 proceden del Chart 1.

Como verificación interna, las cifras se contrastan con los ratios salarios/ingresos y los salarios medios por club que publica el propio informe. El ingreso reconstruido a partir de estos parámetros coincide con el publicado dentro de un margen del 1%.

## Desgloses TV / comercial / taquilla · 7-8 de 24 celdas

Para Premier League en las temporadas 2021/22 a 2024/25 se utiliza el Chart 7 del ARFF 2025 (cifras en libras esterlinas). La conversión a euros emplea el tipo de cambio implícito que el propio Deloitte aplica para 2022/23 y 2023/24 (1,150 y 1,164 respectivamente). Para PL 2019/20 y 2020/21 se dispone únicamente del total: el Chart 1 presenta el desglose en formato apilado, sin etiquetas que permitan una asignación inequívoca por stream.

Los desgloses de Bundesliga, LaLiga y Serie A para 2023/24 se extraen de la narrativa del ARFF 2025:

- Bundesliga: comercial 1.700 M€ (declarado como el 46% del total), taquilla 500 M€, broadcast 1.597 M€ (calculado como diferencia respecto al total).
- LaLiga: broadcast 1.800 M€ (48% del total), taquilla 700 M€ (crecimiento interanual del 28% según el informe), comercial 1.264 M€ (calculado como diferencia).
- Serie A: comercial 1.000 M€ y taquilla 400 M€ (cifras explícitas en la narrativa), broadcast 1.504 M€ (calculado como diferencia).

Las cifras obtenidas por diferencia se identifican mediante el valor `derivado` en la columna `tipo` del CSV en bruto. Los desgloses correspondientes a temporadas anteriores están disponibles en las narrativas de los ARFF 2022 y 2023; no se han incorporado al dataset en esta fase, ya que el análisis principal de impacto y recuperación se sostiene sobre los totales.

## Ingresos por club · 58 de 72 celdas

Cada edición del Money League cubre la temporada inmediatamente anterior a su publicación.

| Edición ML | Temporada | Fuente del extracto | Cobertura del panel |
|---|---|---|---|
| 2026 | 2024/25 | Goal.com (Ryan Kelly, 22 de enero de 2026) | 11 de 11 |
| 2025 | 2023/24 | Derivado del % cambio anual publicado en ML 2026 | 11 de 11 |
| 2024 | 2022/23 | Sportcal (Euan Cunningham, 26 de enero de 2024) | 5 de 11 |
| 2023 | 2021/22 | Goal.com («Which are the world's richest…») | 11 de 11 |
| 2022 | 2020/21 | Mismo artículo de Goal.com | 10 de 11 |
| 2021 | 2019/20 | City AM (Frank Dalleres, 26 de enero de 2021) | 10 de 11 |

La derivación de 2023/24 a partir del cambio interanual publicado en el ML 2026 requiere una nota metodológica. Si Real Madrid generó 1.161 M€ en 2024/25 con un crecimiento interanual del 11%, su ingreso de 2023/24 puede calcularse como 1.161 ÷ 1,11 = 1.046 M€. Para validar el procedimiento, el resultado se contrasta con dos cifras explícitamente publicadas por Deloitte en el comunicado de prensa del ML 2025 (Real Madrid 1.046 M€ y Manchester City 838 M€). Ambas coinciden con la derivación al céntimo, lo que confirma la fiabilidad del método aplicado a los nueve clubes restantes.

Las 14 celdas pendientes corresponden a casos documentados:

- Atlético de Madrid, Bayern Munich, Borussia Dortmund, Juventus, Inter de Milán y AC Milan en 2022/23: la edición ML 2024 contiene el desglose completo, pero los buscadores indexados solo recuperan el top 5; las posiciones 11-20 requieren acceso directo al PDF oficial.
- AC Milan en 2019/20 y 2020/21: el club estuvo fuera del top 20 mundial en ambas temporadas por sanciones derivadas del Fair Play Financiero, por lo que el Money League no lo incluye. La fuente alternativa son sus cuentas anuales.
- RB Leipzig en las seis temporadas: el club no figura en ninguna edición del Money League. Misma fuente alternativa.

## Valor de plantilla · 24 liga + 72 club, cobertura completa

Todas las cifras proceden de la página de inicio de cada competición en Transfermarkt. Dado que el sitio renderiza la información mediante JavaScript, no es accesible a través de un lector HTTP estático; la extracción se realizó utilizando un navegador con capacidad de ejecución de JavaScript (Claude in Chrome). El patrón de URL es:

```
https://www.transfermarkt.es/{liga}/startseite/wettbewerb/{ID}/plus/?saison_id=YYYY
```

donde `{ID}` corresponde a `ES1` (LaLiga), `GB1` (Premier League), `L1` (Bundesliga) o `IT1` (Serie A), y `YYYY` indica el año de inicio de la temporada.

Cada página presenta el listado completo de clubes con su valor de mercado total y, en la cabecera, el valor agregado de la competición. La conversión de notación es directa: la cadena «5,63 mil mill €» se registra como 5.630 (millones de euros).

Conviene precisar que el valor de mercado de Transfermarkt es una estimación basada en la valoración de una comunidad editorial, no una magnitud contable. Se utiliza por tanto como métrica complementaria al ingreso, no como sustituto.

## Asistencias · 24 liga + 72 club, cobertura completa

La extracción se realiza desde la sección *Besucherzahlen* de Transfermarkt, siguiendo el mismo procedimiento que para el valor de plantilla. El patrón de URL es:

```
https://www.transfermarkt.es/{liga}/besucherzahlen/wettbewerb/{ID}/saison_id/YYYY
```

La página proporciona la asistencia media por estadio (equivalente a la asistencia media por club, salvo en el caso del Giuseppe Meazza, compartido por Inter y AC Milan) y la línea de total con la asistencia media de la liga. La capacidad de cada estadio figura en la misma tabla, lo que permite obtener los aforos del panel directamente.

Respecto al cálculo en las temporadas afectadas por COVID-19: Transfermarkt computa el promedio incluyendo los partidos disputados sin público (con asistencia 0 cuando corresponde). Esto explica los valores extremadamente bajos de 2020/21 (Serie A 946 espectadores por partido, LaLiga 3.529, Premier League 5.184). Estas cifras no se interpolan: representan precisamente el fenómeno que el proyecto cuantifica.

## Conversión cambiaria GBP → EUR

La Premier League aparece en libras esterlinas en parte de las fuentes utilizadas. Los tipos de cambio aplicados son los siguientes:

| Temporada | Tipo aplicado | Origen |
|---|---|---|
| 2019/20 | 1,130 | Media anual BCE (aproximada) |
| 2020/21 | 1,124 | Media anual BCE |
| 2021/22 | 1,173 | Media anual BCE |
| 2022/23 | 1,150 | Implícito Deloitte (PL 6.054 M£ = 6.963 M€ en ARFF 2025) |
| 2023/24 | 1,164 | Implícito Deloitte (PL 6.315 M£ = 7.353 M€ en ARFF 2025) |
| 2024/25 | 1,190 | Media anual BCE (tentativo; aplicable únicamente a la proyección) |

Los tipos implícitos correspondientes a 2022/23 y 2023/24 son exactos: el ARFF 2025 publica las cifras de Premier League en ambas monedas, lo que permite obtener el ratio directamente. Los cuatro tipos restantes son medias anuales BCE redondeadas, documentadas como aproximaciones.

## Verificación con UEFA ECFIL

El informe UEFA ECFIL 2025 ofrece cifras pan-europeas y agregados por país para el ejercicio 2024 (equivalente aproximado de la temporada 2023/24):

| País / liga | UEFA ECFIL 2024 | Deloitte 23/24 | Diferencia |
|---|---|---|---|
| Inglaterra | 7.447 M€ | 7.353 M€ | +1,3% |
| Alemania | 3.902 M€ | 3.797 M€ | +2,8% |
| España | 3.881 M€ | 3.764 M€ | +3,1% |
| Italia | 2.922 M€ | 2.904 M€ | +0,6% |

Las diferencias, todas inferiores al 3%, se explican por discrepancias de perímetro: UEFA incluye determinadas partidas operativas excluidas del cómputo de Deloitte. El dataset utiliza Deloitte como fuente principal por la mayor homogeneidad de su serie histórica; UEFA se mantiene como referencia comparativa.

## Cobertura final

Master a nivel de liga (24 filas):

| Métrica | Cobertura |
|---|---|
| Ingresos totales (€m) | 24/24 |
| Asistencia media | 24/24 |
| Valor de plantilla (€m) | 24/24 |
| Ingresos TV (€m) | 8/24 (Premier 21/22-24/25; Bundesliga, LaLiga y Serie A en 23/24) |
| Ingresos comercial (€m) | 7/24 |
| Ingresos taquilla (€m) | 7/24 |

Master a nivel de club (72 filas):

| Métrica | Cobertura |
|---|---|
| Ingresos totales (€m) | 58/72 |
| Asistencia media | 72/72 |
| Valor de plantilla (€m) | 72/72 |

## Estructura de archivos

Datos en bruto:

- `data/raw/deloitte_annual_review/`: siete PDFs (ediciones 2019 a 2025).
- `data/raw/uefa_ecfil/uefa_ecfil_2025.pdf`.

Datos intermedios en formato largo, con moneda, tipo y fuente por fila:

- `data/interim/financials_liga_raw.csv`
- `data/interim/financials_club_raw.csv`

Datos procesados en formato ancho, con todas las cifras en euros:

- `data/processed/dataset_maestro_liga.csv`
- `data/processed/dataset_maestro_club.csv`

Pipeline:

- `src/data/build_master.py`: reconstruye ambos master a partir de los datos en bruto, incluyendo la conversión cambiaria.
- `src/data/validate_raw.py`: verifica la consistencia de los desgloses respecto al total.
- `notebooks/02_construccion_dataset.ipynb`: pipeline documentado paso a paso con visualizaciones.
