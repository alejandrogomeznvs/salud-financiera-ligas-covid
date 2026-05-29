# Diccionario de variables

Descripción de cada variable presente en los dos master del proyecto. La trazabilidad de cada cifra concreta hasta su fuente original se documenta en `fuentes.md`.

## Convenciones generales

Moneda canónica: euro en millones, identificada mediante el sufijo `_eur_m`. Las cifras originalmente reportadas en libras esterlinas —Premier League en determinadas ediciones de Deloitte— se convierten aplicando el tipo de cambio documentado en `fuentes.md` para cada temporada.

Las temporadas se codifican con el formato `AAAA/AA` (2019/20, 2020/21, etc.). La variable paralela `temporada_inicio_anio` recoge el año de inicio como entero, facilitando la ordenación cronológica y la representación en ejes temporales.

Las celdas vacías representan huecos reales en los datos, no valores cero. Las cifras obtenidas por cálculo a partir de otras (típicamente, por diferencia respecto a un total) se identifican mediante la etiqueta `derivado` en la columna de fuente del CSV en bruto.

## Fase COVID

Variable categórica que clasifica cada temporada según su posición respecto a la pandemia:

| Temporada | `fase_covid` |
|---|---|
| 2019/20 | Impacto inicial |
| 2020/21 | Durante |
| 2021/22 | Reapertura gradual |
| 2022/23 | Recuperación |
| 2023/24 | Recuperación |
| 2024/25 | Post |

La ventana temporal del proyecto no incluye una temporada estrictamente pre-pandémica; la temporada 2019/20 actúa como referencia de impacto inicial, dado que la pandemia COVID-19 afectó únicamente a su tramo final. Un baseline previo más limpio requeriría incorporar la temporada 2018/19, fuera del alcance establecido.

## `dataset_maestro_liga.csv` · 24 filas

Una fila por liga y temporada (cuatro ligas × seis temporadas).

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `liga` | texto | — | LaLiga, Premier League, Bundesliga o Serie A |
| `pais` | texto | — | España, Inglaterra, Alemania o Italia |
| `temporada` | texto | — | Formato AAAA/AA |
| `temporada_inicio_anio` | entero | año | Año de inicio de la temporada |
| `fase_covid` | texto | — | Ver tabla precedente |
| `ingresos_totales_eur_m` | decimal | M€ | Ingresos agregados de los clubes de la liga |
| `ingresos_tv_eur_m` | decimal | M€ | Ingresos por derechos de broadcast |
| `ingresos_comercial_eur_m` | decimal | M€ | Ingresos comerciales y patrocinios |
| `ingresos_taquilla_eur_m` | decimal | M€ | Ingresos por taquilla (matchday) |
| `asistencia_media` | entero | espectadores | Promedio de asistencia por partido en la liga |
| `valor_plantilla_eur_m` | decimal | M€ | Valor de mercado agregado de la liga (Transfermarkt) |
| `fuentes` | texto | — | Fuentes que contribuyen datos a la fila |

Restricción de consistencia: en las filas con desglose completo, la suma de las partidas TV, comercial y taquilla debe coincidir con el ingreso total dentro de un margen del 1%. El script `src/data/validate_raw.py` ejecuta esta verificación.

## `dataset_maestro_club.csv` · 72 filas

Una fila por club y temporada (cuatro ligas × tres clubes × seis temporadas).

| Columna | Tipo | Unidad | Descripción |
|---|---|---|---|
| `liga` | texto | — | Liga a la que pertenece el club |
| `club` | texto | — | Denominación del club |
| `temporada` | texto | — | Formato AAAA/AA |
| `temporada_inicio_anio` | entero | año | Año de inicio de la temporada |
| `fase_covid` | texto | — | Ver tabla precedente |
| `ingresos_totales_eur_m` | decimal | M€ | Ingresos totales del club (Deloitte Money League) |
| `asistencia_media` | entero | espectadores | Promedio de asistencia en partidos disputados como local |
| `aforo_estadio` | entero | plazas | Capacidad nominal del estadio del club |
| `ocupacion_pct` | decimal | % | Cociente `asistencia_media / aforo_estadio × 100` |
| `valor_plantilla_eur_m` | decimal | M€ | Valor de mercado de la plantilla (Transfermarkt) |
| `fuentes` | texto | — | Fuentes que contribuyen datos a la fila |

Los desgloses por stream (TV, comercial, taquilla) a nivel de club no se incluyen en esta versión del master: están disponibles en el Money League pero requieren extracción adicional, y el análisis principal de impacto y recuperación se sostiene sobre el ingreso total.

La capacidad `aforo_estadio` se almacena como valor constante por club en `data/interim/aforos_clubes.csv`, con la referencia nominal del estadio. La ocupación derivada debe interpretarse con dos salvedades documentadas: el Santiago Bernabéu operó con capacidad reducida durante la temporada 2022/23 por las obras de remodelación, y FC Barcelona disputó las temporadas 2023/24 y 2024/25 en el Estadi Olímpic Lluís Companys mientras se renovaba el Spotify Camp Nou. En ambos casos la ocupación calculada respecto al aforo nominal resulta inferior a la efectivamente alcanzada en el estadio utilizado.

## Panel de clubes

Selección de los tres principales clubes por ingresos en cada liga. El criterio y la justificación se documentan en `PLAN_PROYECTO.md`.

| Liga | Clubes |
|---|---|
| LaLiga | Real Madrid, FC Barcelona, Atlético de Madrid |
| Premier League | Manchester City, Manchester United, Liverpool |
| Bundesliga | Bayern Munich, Borussia Dortmund, RB Leipzig |
| Serie A | Juventus, Inter de Milán, AC Milan |
