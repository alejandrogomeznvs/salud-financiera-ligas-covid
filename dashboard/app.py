import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ligas europeas post-COVID",
    page_icon="⚽",
    layout="wide",
)

REPO = Path(__file__).parent.parent
COLORES = {
    "LaLiga":         "#e74c3c",
    "Premier League": "#3498db",
    "Bundesliga":     "#f39c12",
    "Serie A":        "#27ae60",
}
LIGAS_DEFAULT = ["Premier League", "LaLiga", "Bundesliga", "Serie A"]

PLOT_LAYOUT = dict(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="sans-serif", size=12),
    margin=dict(t=50, b=50, l=10, r=10),
)

def covid_band():
    return dict(
        type="rect", xref="x", yref="paper",
        x0=2019.5, x1=2021.5, y0=0, y1=1,
        fillcolor="rgba(150,150,150,0.10)", line_width=0, layer="below",
    )

def fmt_temp(y):
    return f"{y}/{str(y + 1)[2:]}"

def xticks_from(years):
    return list(years), [fmt_temp(y) for y in years]


# ── Datos ────────────────────────────────────────────────────────────────────
@st.cache_data
def cargar_datos():
    liga = pd.read_csv(REPO / "data" / "processed" / "dataset_maestro_liga.csv")
    club = pd.read_csv(REPO / "data" / "processed" / "dataset_maestro_club.csv")
    return liga, club

liga, club = cargar_datos()
TEMPORADAS = sorted(liga["temporada_inicio_anio"].unique())


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚽ Ligas post-COVID")
    st.caption("Análisis financiero 2019/20 – 2024/25")
    st.divider()
    ligas_sel = st.multiselect("Ligas visibles", LIGAS_DEFAULT, default=LIGAS_DEFAULT)
    rango = st.select_slider(
        "Rango de temporadas",
        options=TEMPORADAS,
        value=(TEMPORADAS[0], TEMPORADAS[-1]),
        format_func=fmt_temp,
    )
    st.divider()
    st.caption(
        "**Fuentes:** Deloitte Annual Review of Football Finance · "
        "Deloitte Football Money League · UEFA ECFIL 2025 · Transfermarkt"
    )

if not ligas_sel:
    st.warning("Selecciona al menos una liga en el panel lateral.")
    st.stop()

liga_f = liga[liga["liga"].isin(ligas_sel) & liga["temporada_inicio_anio"].between(*rango)]
club_f = club[club["liga"].isin(ligas_sel) & club["temporada_inicio_anio"].between(*rango)]


# ── Cabecera ─────────────────────────────────────────────────────────────────
st.markdown("# Salud financiera de las grandes ligas europeas post-COVID")
st.markdown(
    "¿Cómo afectó el COVID-19 a los ingresos de LaLiga, Premier League, Bundesliga y Serie A? "
    "¿Cuánto tardaron en recuperarse? Este análisis cubre seis temporadas (2019/20 – 2024/25) "
    "y examina ingresos, asistencia, estructura de ingresos y los 12 principales clubes."
)

# ── Hallazgos clave ───────────────────────────────────────────────────────────
_pivot  = liga.pivot(index="temporada_inicio_anio", columns="liga", values="ingresos_totales_eur_m")
_asist  = liga.pivot(index="temporada_inicio_anio", columns="liga", values="asistencia_media")
_irc    = _pivot.div(_pivot.loc[2019]) * 100
_caida  = ((_pivot.loc[2020] - _pivot.loc[2019]) / _pivot.loc[2019] * 100)
_caida_a= ((_asist.loc[2020]  - _asist.loc[2019])  / _asist.loc[2019]  * 100)

_irc_last   = {l: _irc[l].dropna().iloc[-1] for l in LIGAS_DEFAULT if l in _irc.columns}
_mejor_liga = max(_irc_last, key=_irc_last.get)
_mas_afect  = _caida[LIGAS_DEFAULT].idxmin()
_rec_years  = {}
for _l in LIGAS_DEFAULT:
    if _l in _irc.columns:
        _s = _irc[_l]; _c = _s[(_s.index >= 2021) & (_s >= 100)]
        if len(_c): _rec_years[_l] = int(_c.index[0])
_primera_rec = fmt_temp(min(_rec_years.values())) if _rec_years else "—"
_ultima_rec  = fmt_temp(max(_rec_years.values())) if _rec_years else "—"
_caida_ing_media  = _caida[LIGAS_DEFAULT].mean()
_caida_asi_media  = _caida_a[LIGAS_DEFAULT].mean()

st.divider()
st.markdown("#### Hallazgos clave")
h1, h2, h3, h4 = st.columns(4)
h1.metric(
    "Liga con mayor crecimiento",
    _mejor_liga,
    f"+{_irc_last[_mejor_liga] - 100:.0f}% vs pre-COVID",
    help="Comparado con la temporada 2019/20",
)
h2.metric(
    "Liga más afectada por COVID",
    _mas_afect,
    f"{_caida[_mas_afect]:.1f}% de caída en 2020/21",
    delta_color="inverse",
    help="Caída de ingresos en 2020/21 respecto a 2019/20",
)
h3.metric(
    "Ingresos vs asistencia (2020/21)",
    f"−{abs(_caida_ing_media):.1f}% ingresos",
    f"−{abs(_caida_asi_media):.0f}% asistencia",
    delta_color="off",
    help="La TV amortiguó el golpe: los ingresos cayeron mucho menos que la asistencia (media de las 4 ligas).",
)
h4.metric(
    "Recuperación completa",
    f"{_primera_rec} – {_ultima_rec}",
    "Todas las ligas superaron el nivel pre-COVID",
    delta_color="off",
    help="Rango de temporadas en que cada liga superó sus ingresos de 2019/20",
)
st.divider()


# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs([
    "📈 Evolución de ingresos",
    "🦠 Impacto COVID",
    "💰 Estructura de ingresos",
    "🏟️ Panel de clubes",
])


# ════════════════════════════════════════════════════════════════════════════
# TAB 1 — Evolución de ingresos
# ════════════════════════════════════════════════════════════════════════════
with tab1:

    # KPIs: último dato disponible por liga + crecimiento vs 2019/20
    kpi_cols = st.columns(len(ligas_sel))
    for col, lig in zip(kpi_cols, ligas_sel):
        serie = (
            liga[liga["liga"] == lig]
            .dropna(subset=["ingresos_totales_eur_m"])
            .sort_values("temporada_inicio_anio")
        )
        if serie.empty:
            continue
        ultimo = serie.iloc[-1]
        val    = ultimo["ingresos_totales_eur_m"]
        anio   = int(ultimo["temporada_inicio_anio"])
        base   = serie[serie["temporada_inicio_anio"] == 2019]["ingresos_totales_eur_m"]
        delta  = f"+{(val / base.values[0] - 1) * 100:.0f}% vs pre-COVID" if not base.empty else None
        col.metric(
            label=f"**{lig}** · {fmt_temp(anio)}",
            value=f"€{val:,.0f} M",
            delta=delta,
            help="Crecimiento respecto a la temporada 2019/20",
        )

    st.divider()

    # Gráfico principal
    years_rango = sorted(liga_f["temporada_inicio_anio"].unique())
    fig = go.Figure()
    for lig in ligas_sel:
        sub = (
            liga_f[liga_f["liga"] == lig]
            .dropna(subset=["ingresos_totales_eur_m"])
            .sort_values("temporada_inicio_anio")
        )
        fig.add_trace(go.Scatter(
            x=sub["temporada_inicio_anio"],
            y=sub["ingresos_totales_eur_m"],
            mode="lines+markers",
            name=lig,
            line=dict(color=COLORES[lig], width=2.5),
            marker=dict(size=7, line=dict(width=1, color="white")),
            hovertemplate=f"<b>{lig}</b><br>%{{x}}: €%{{y:,.0f}} M<extra></extra>",
        ))

    fig.add_shape(covid_band())
    fig.add_annotation(
        x=2020.5, yref="paper", y=0.97,
        text="Estadios cerrados", showarrow=False,
        font=dict(color="#888", size=11), bgcolor="rgba(255,255,255,0.8)",
    )
    yt, yl = xticks_from(years_rango)
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Ingresos totales por liga", font=dict(size=15)),
        xaxis=dict(tickvals=yt, ticktext=yl, tickangle=30, showgrid=False),
        yaxis=dict(title="Ingresos totales (M€)", gridcolor="#f0f0f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="x unified",
        height=430,
    )
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "La banda gris marca las temporadas afectadas por el COVID. "
        "La Premier League no tiene dato confirmado para 2024/25 (edición Deloitte pendiente de publicación)."
    )

    # Tabla de crecimiento total del periodo
    st.divider()
    st.markdown("#### Crecimiento total del periodo analizado")
    crec_rows = []
    for lig in ligas_sel:
        sub  = liga[liga["liga"] == lig].sort_values("temporada_inicio_anio")
        v19  = sub[sub["temporada_inicio_anio"] == 2019]["ingresos_totales_eur_m"]
        last = sub.dropna(subset=["ingresos_totales_eur_m"]).iloc[-1]
        if not v19.empty:
            crec = (last["ingresos_totales_eur_m"] / v19.values[0] - 1) * 100
            crec_rows.append({
                "Liga": lig,
                "2019/20 (M€)": int(v19.values[0]),
                "Temporada último dato": fmt_temp(int(last["temporada_inicio_anio"])),
                "Último dato (M€)": int(last["ingresos_totales_eur_m"]),
                "Crecimiento": f"+{crec:.1f}%",
            })
    if crec_rows:
        st.dataframe(pd.DataFrame(crec_rows).set_index("Liga"), use_container_width=True)

    with st.expander("Ver serie completa de ingresos"):
        pivot = liga_f.pivot(index="temporada", columns="liga", values="ingresos_totales_eur_m")
        cols_ord = [l for l in ligas_sel if l in pivot.columns]
        st.dataframe(pivot[cols_ord].round(0), use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# TAB 2 — Impacto COVID
# ════════════════════════════════════════════════════════════════════════════
with tab2:

    liga_all   = liga[liga["liga"].isin(ligas_sel)]
    pivot_ing  = liga_all.pivot(index="temporada_inicio_anio", columns="liga", values="ingresos_totales_eur_m")
    pivot_asist = liga_all.pivot(index="temporada_inicio_anio", columns="liga", values="asistencia_media")

    if 2019 not in pivot_ing.index:
        st.info("Amplía el rango hasta 2019/20 para ver el análisis de impacto COVID.")
        st.stop()

    irc = pivot_ing.div(pivot_ing.loc[2019]) * 100

    # Callout con hallazgo clave
    if 2020 in pivot_ing.index and len(ligas_sel) > 0:
        caida_all = ((pivot_ing.loc[2020] - pivot_ing.loc[2019]) / pivot_ing.loc[2019] * 100)
        mas_afectada = caida_all[ligas_sel].idxmin()
        menos_afect  = caida_all[ligas_sel].idxmax()
        irc_series   = {l: irc[l].dropna().iloc[-1] for l in ligas_sel if l in irc.columns and not irc[l].dropna().empty}
        if irc_series:
            mejor_rec = max(irc_series, key=irc_series.get)
            st.info(
                f"**Dato clave:** La **{mas_afectada}** fue la más afectada en el pico COVID "
                f"({caida_all[mas_afectada]:.1f}% de caída en ingresos). "
                f"La **{mejor_rec}** es la que más ha crecido desde entonces "
                f"(IRC {irc_series[mejor_rec]:.0f} — un {irc_series[mejor_rec]-100:.0f}% por encima del nivel pre-COVID)."
            )

    # IRC — gráfico principal
    st.markdown("### ¿Cuándo recuperó cada liga su nivel de ingresos pre-COVID?")
    st.caption(
        "El IRC (Índice de Recuperación COVID) mide los ingresos de cada temporada "
        "respecto a 2019/20 = 100. Cruzar la línea de 100 significa haber recuperado el nivel anterior al COVID."
    )

    años_all = sorted(liga_all["temporada_inicio_anio"].unique())
    fig_irc  = go.Figure()
    for lig in ligas_sel:
        if lig not in irc.columns:
            continue
        sub = irc[lig]
        fig_irc.add_trace(go.Scatter(
            x=sub.index, y=sub.values,
            mode="lines+markers", name=lig,
            line=dict(color=COLORES[lig], width=2.5),
            marker=dict(size=8, line=dict(width=1, color="white")),
            connectgaps=True,
            hovertemplate=f"<b>{lig}</b><br>IRC: %{{y:.1f}}<extra></extra>",
        ))
        # Marcar punto de recuperación
        rec = sub[(sub.index >= 2021) & (sub >= 100)]
        if not rec.empty:
            fig_irc.add_annotation(
                x=rec.index[0], y=rec.values[0],
                text=f"✓ {fmt_temp(rec.index[0])}",
                showarrow=True, arrowhead=2, arrowsize=0.8,
                ax=30, ay=-30,
                font=dict(color=COLORES[lig], size=10),
                arrowcolor=COLORES[lig],
            )

    fig_irc.add_hline(
        y=100, line_dash="dash", line_color="#888", opacity=0.6,
        annotation_text="Nivel pre-COVID (100)",
        annotation_position="bottom right",
        annotation_font_color="#888",
    )
    fig_irc.add_shape(covid_band())
    yt, yl = xticks_from(años_all)
    fig_irc.update_layout(
        **PLOT_LAYOUT,
        xaxis=dict(tickvals=yt, ticktext=yl, tickangle=30, showgrid=False),
        yaxis=dict(title="IRC (base 2019/20 = 100)", gridcolor="#f0f0f0"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        hovermode="x unified",
        height=430,
    )
    st.plotly_chart(fig_irc, use_container_width=True)

    st.divider()
    col1, col2 = st.columns([1, 1])

    # Tabla resumen
    with col1:
        st.markdown("#### Resumen del impacto por liga")
        if 2020 in pivot_ing.index:
            caida    = ((pivot_ing.loc[2020] - pivot_ing.loc[2019]) / pivot_ing.loc[2019] * 100).round(1)
            rec_dict = {}
            irc_last = {}
            for lig in ligas_sel:
                if lig not in irc.columns:
                    continue
                serie = irc[lig]
                cands = serie[(serie.index >= 2021) & (serie >= 100)]
                rec_dict[lig] = fmt_temp(int(cands.index[0])) if len(cands) else "Pendiente"
                s = serie.dropna()
                irc_last[lig] = f"{s.iloc[-1]:.0f}" if not s.empty else "—"

            df_res = pd.DataFrame({
                "Caída pico 2020/21 (%)": caida[ligas_sel].apply(lambda v: f"{v:.1f}%"),
                "1ª temporada recuperada": pd.Series(rec_dict),
                "IRC último dato":         pd.Series(irc_last),
            }, index=ligas_sel)
            st.dataframe(df_res, use_container_width=True)

    # Caída barras — colores distintos para ingresos vs asistencia
    with col2:
        st.markdown("#### Ingresos vs asistencia: la magnitud del impacto en 2020/21")
        st.caption(
            "Los derechos de TV amortiguaron la caída de ingresos. "
            "La asistencia cayó casi al 0% porque los estadios estuvieron cerrados toda la temporada."
        )
        if 2019 in pivot_ing.index and 2020 in pivot_ing.index:
            c_ing   = ((pivot_ing.loc[2020]   - pivot_ing.loc[2019])   / pivot_ing.loc[2019]   * 100).round(1)
            c_asist = ((pivot_asist.loc[2020] - pivot_asist.loc[2019]) / pivot_asist.loc[2019] * 100).round(1)

            fig_bar = go.Figure()
            fig_bar.add_trace(go.Bar(
                name="Caída de ingresos totales",
                x=ligas_sel,
                y=[c_ing.get(l, 0) for l in ligas_sel],
                marker_color="#e74c3c",
                text=[f"{c_ing.get(l, 0):.1f}%" for l in ligas_sel],
                textposition="outside",
                textfont=dict(color="#e74c3c"),
            ))
            fig_bar.add_trace(go.Bar(
                name="Caída de asistencia media",
                x=ligas_sel,
                y=[c_asist.get(l, 0) for l in ligas_sel],
                marker_color="#95a5a6",
                text=[f"{c_asist.get(l, 0):.1f}%" for l in ligas_sel],
                textposition="outside",
                textfont=dict(color="#555"),
            ))
            fig_bar.update_layout(
                **PLOT_LAYOUT,
                barmode="group",
                yaxis=dict(title="Variación vs 2019/20 (%)", gridcolor="#f0f0f0"),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
                height=340,
            )
            st.plotly_chart(fig_bar, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# TAB 3 — Estructura de ingresos
# ════════════════════════════════════════════════════════════════════════════
with tab3:

    st.markdown("### ¿De dónde viene el dinero de cada liga?")
    st.caption(
        "Los ingresos de una liga se dividen en tres grandes fuentes: "
        "**derechos de televisión**, **ingresos comerciales** (patrocinios, merchandising) "
        "y **taquilla** (entradas). El desglose completo está disponible para 2023/24 en las cuatro ligas."
    )

    snap = (
        liga[(liga["temporada_inicio_anio"] == 2023) & liga["ingresos_tv_eur_m"].notna() & liga["liga"].isin(ligas_sel)]
        .copy()
        .set_index("liga")
    )

    if snap.empty:
        st.info("Sin datos de desglose para las ligas seleccionadas en 2023/24.")
    else:
        snap["peso_tv"]        = snap["ingresos_tv_eur_m"]        / snap["ingresos_totales_eur_m"] * 100
        snap["peso_comercial"] = snap["ingresos_comercial_eur_m"] / snap["ingresos_totales_eur_m"] * 100
        snap["peso_taquilla"]  = snap["ingresos_taquilla_eur_m"]  / snap["ingresos_totales_eur_m"] * 100
        ligas_snap = [l for l in LIGAS_DEFAULT if l in snap.index]

        col1, col2 = st.columns([3, 2])

        with col1:
            st.markdown("#### Composición porcentual de ingresos — temporada 2023/24")
            fig_pct = go.Figure()
            for stream, color, label in [
                ("peso_tv",        "#3498db", "TV / Derechos audiovisuales"),
                ("peso_comercial", "#f39c12", "Comercial (patrocinios y merchandising)"),
                ("peso_taquilla",  "#e74c3c", "Taquilla (entradas)"),
            ]:
                vals = [snap.loc[l, stream] for l in ligas_snap if l in snap.index]
                fig_pct.add_trace(go.Bar(
                    name=label,
                    y=ligas_snap,
                    x=vals,
                    orientation="h",
                    marker_color=color,
                    text=[f"{v:.0f}%" for v in vals],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(color="white", size=12),
                ))
            fig_pct.update_layout(
                **PLOT_LAYOUT,
                barmode="stack",
                xaxis=dict(title="% sobre ingresos totales", range=[0, 100], showgrid=False),
                yaxis=dict(showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
                height=280,
            )
            st.plotly_chart(fig_pct, use_container_width=True)
            st.caption(
                "La TV domina en todas las ligas, pero con diferente peso. "
                "La Bundesliga tiene el mayor peso comercial gracias a los acuerdos de patrocinio del Bayern Munich. "
                "La Serie A es la más dependiente de la TV y la de menor taquilla en valores absolutos."
            )

        with col2:
            st.markdown("#### Valores absolutos 2023/24 (M€)")
            tabla_snap = snap.loc[ligas_snap, [
                "ingresos_tv_eur_m", "ingresos_comercial_eur_m",
                "ingresos_taquilla_eur_m", "ingresos_totales_eur_m",
            ]].rename(columns={
                "ingresos_tv_eur_m":        "TV",
                "ingresos_comercial_eur_m": "Comercial",
                "ingresos_taquilla_eur_m":  "Taquilla",
                "ingresos_totales_eur_m":   "Total",
            }).round(0).astype(int)
            st.dataframe(tabla_snap, use_container_width=True)
            st.markdown(" ")

        st.divider()

        col3, col4 = st.columns(2)

        with col3:
            st.markdown("#### Ingresos absolutos por fuente — 2023/24")
            fig_abs = go.Figure()
            for stream, color, label in [
                ("ingresos_tv_eur_m",        "#3498db", "TV"),
                ("ingresos_comercial_eur_m", "#f39c12", "Comercial"),
                ("ingresos_taquilla_eur_m",  "#e74c3c", "Taquilla"),
            ]:
                vals = [snap.loc[l, stream] for l in ligas_snap if l in snap.index]
                fig_abs.add_trace(go.Bar(
                    name=label,
                    x=ligas_snap,
                    y=vals,
                    marker_color=color,
                    text=[f"€{v:.0f}M" for v in vals],
                    textposition="inside",
                    insidetextanchor="middle",
                    textfont=dict(color="white"),
                ))
            fig_abs.update_layout(
                **PLOT_LAYOUT,
                barmode="stack",
                yaxis=dict(title="M€", gridcolor="#f0f0f0"),
                xaxis=dict(showgrid=False),
                legend=dict(orientation="h", yanchor="bottom", y=1.02),
                height=340,
            )
            st.plotly_chart(fig_abs, use_container_width=True)

        with col4:
            st.markdown("#### ¿Las ligas más dependientes de taquilla cayeron más durante el COVID?")
            st.caption(
                "Scatter entre el peso de taquilla en 2023/24 y la caída de ingresos en el pico COVID (2020/21). "
                "A mayor dependencia de taquilla, cabría esperar mayor impacto — pero los derechos TV actuaron como colchón."
            )
            pivot_ing_all = liga.pivot(index="temporada_inicio_anio", columns="liga", values="ingresos_totales_eur_m")
            if 2019 in pivot_ing_all.index and 2020 in pivot_ing_all.index:
                caida_covid = ((pivot_ing_all.loc[2020] - pivot_ing_all.loc[2019]) / pivot_ing_all.loc[2019] * 100)
                fig_sc = go.Figure()
                for lig in ligas_snap:
                    if lig not in caida_covid.index:
                        continue
                    fig_sc.add_trace(go.Scatter(
                        x=[snap.loc[lig, "peso_taquilla"]],
                        y=[caida_covid[lig]],
                        mode="markers+text",
                        marker=dict(color=COLORES[lig], size=16, line=dict(width=1.5, color="white")),
                        text=[lig],
                        textposition="top center",
                        textfont=dict(size=11),
                        showlegend=False,
                        hovertemplate=f"<b>{lig}</b><br>Taquilla: %{{x:.1f}}%<br>Caída COVID: %{{y:.1f}}%<extra></extra>",
                    ))
                fig_sc.update_layout(
                    **PLOT_LAYOUT,
                    xaxis=dict(title="Peso taquilla en ingresos 2023/24 (%)", showgrid=False, range=[5, 25]),
                    yaxis=dict(title="Caída de ingresos en 2020/21 (%)", gridcolor="#f0f0f0"),
                    height=340,
                )
                st.plotly_chart(fig_sc, use_container_width=True)


# ════════════════════════════════════════════════════════════════════════════
# TAB 4 — Panel de clubes
# ════════════════════════════════════════════════════════════════════════════
with tab4:

    st.markdown("### Comparativa de clubes")
    st.caption(
        "Selecciona cualquier combinación de los 12 clubes del panel, de una o varias ligas. "
        "Las líneas se colorean por liga para facilitar la comparación entre competiciones."
    )
    st.divider()

    # Selector de clubes: default = los 3 de la primera liga seleccionada
    todos_los_clubes = (
        club[club["liga"].isin(ligas_sel)]
        .sort_values(["liga", "club"])[["liga", "club"]]
        .drop_duplicates()
    )
    opciones_club = {
        row["club"]: row["liga"]
        for _, row in todos_los_clubes.iterrows()
    }
    liga_default   = ligas_sel[0]
    clubes_default = sorted(club[club["liga"] == liga_default]["club"].unique())
    clubes_sel = st.multiselect(
        "Clubes — selecciona de cualquier liga",
        options=list(opciones_club.keys()),
        default=clubes_default,
        format_func=lambda c: f"{c}  ({opciones_club[c]})",
    )

    if not clubes_sel:
        st.warning("Selecciona al menos un club.")
        st.stop()

    club_sub = (
        club_f[club_f["club"].isin(clubes_sel)]
        .sort_values("temporada_inicio_anio")
    )
    años_c, labels_c = xticks_from(sorted(club_sub["temporada_inicio_anio"].unique()))

    # 3 tonos por liga: oscuro / medio / claro — distingue club Y liga a la vez
    TONOS = {
        "Premier League": ["#0a2744", "#2980b9", "#aed6f1"],
        "LaLiga":         ["#6e1b18", "#e74c3c", "#fadbd8"],
        "Bundesliga":     ["#7d4a05", "#e67e22", "#fce3be"],
        "Serie A":        ["#0b5226", "#27ae60", "#abebc6"],
    }

    def grafico_clubes_cross(df, y_col, titulo, ytitle):
        fig = go.Figure()
        conteo_liga = {}
        for nombre, grp in df.groupby("club"):
            grp_s = grp.sort_values("temporada_inicio_anio").dropna(subset=[y_col])
            if grp_s.empty:
                continue
            lig   = grp_s["liga"].iloc[0]
            idx   = conteo_liga.get(lig, 0)
            conteo_liga[lig] = idx + 1
            color = TONOS.get(lig, ["#555", "#888", "#bbb"])[idx % 3]
            fig.add_trace(go.Scatter(
                x=grp_s["temporada_inicio_anio"],
                y=grp_s[y_col],
                mode="lines+markers",
                name=f"{nombre} ({lig})",
                line=dict(color=color, width=2.2),
                marker=dict(size=7, color=color, line=dict(width=1, color="white")),
                connectgaps=True,
                hovertemplate=f"<b>{nombre}</b> ({lig})<br>%{{x}}: %{{y:,.1f}}<extra></extra>",
            ))
        fig.add_shape(covid_band())
        fig.update_layout(
            **PLOT_LAYOUT,
            title=dict(text=titulo, font=dict(size=14)),
            xaxis=dict(tickvals=años_c, ticktext=labels_c, tickangle=30, showgrid=False),
            yaxis=dict(title=ytitle, gridcolor="#f0f0f0"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02),
            hovermode="x unified",
            height=380,
        )
        return fig

    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(
            grafico_clubes_cross(club_sub, "ingresos_totales_eur_m", "Ingresos totales (M€)", "M€"),
            use_container_width=True,
        )
        st.caption("RB Leipzig no figura en el Deloitte Money League; sus ingresos aparecen como nulos.")

    with col2:
        st.plotly_chart(
            grafico_clubes_cross(club_sub, "asistencia_media", "Asistencia media por partido", "Espectadores"),
            use_container_width=True,
        )
        st.caption("El valor 0 en 2020/21 refleja el cierre total de estadios durante esa temporada.")

    col3, col4 = st.columns(2)
    with col3:
        st.plotly_chart(
            grafico_clubes_cross(club_sub, "valor_plantilla_eur_m", "Valor de plantilla (M€)", "M€"),
            use_container_width=True,
        )
        st.caption("Estimaciones de mercado de Transfermarkt. No son cifras contables.")

    with col4:
        # Ocupación con línea de referencia al 100 %
        fig_oc = grafico_clubes_cross(club_sub, "ocupacion_pct", "Ocupación del estadio (%)", "%")
        fig_oc.add_hline(
            y=100, line_dash="dot", line_color="#888", opacity=0.5,
            annotation_text="Aforo completo (100%)",
            annotation_position="bottom right",
            annotation_font_color="#888",
        )
        fig_oc.update_layout(yaxis=dict(range=[0, 115], gridcolor="#f0f0f0"))
        st.plotly_chart(fig_oc, use_container_width=True)
        st.caption("Real Madrid en 2022/23: aforo reducido por obras en el Bernabéu.")

    with st.expander("Ver datos completos de los clubes seleccionados"):
        cols_show = ["liga", "club", "temporada", "ingresos_totales_eur_m",
                     "asistencia_media", "ocupacion_pct", "valor_plantilla_eur_m"]
        st.dataframe(
            club_sub[cols_show]
            .rename(columns={
                "liga": "Liga", "club": "Club", "temporada": "Temporada",
                "ingresos_totales_eur_m": "Ingresos (M€)",
                "asistencia_media": "Asistencia media",
                "ocupacion_pct": "Ocupación (%)",
                "valor_plantilla_eur_m": "Valor plantilla (M€)",
            })
            .set_index(["Liga", "Club", "Temporada"])
            .round(1),
            use_container_width=True,
        )
