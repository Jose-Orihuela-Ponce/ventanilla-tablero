import json
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


st.set_page_config(page_title="Delitos reportados en Ventanilla")
st.title("Delitos reportados en Ventanilla")
st.caption("Enero a junio de 2022")

datos = json.loads(Path(__file__).with_name("conteos.json").read_text(encoding="utf-8"))
grupo = st.selectbox("Grupo de delito", list(datos))
seleccion = datos[grupo]
referencia = datos["Todos"]["zonas"]
zonas = sorted(referencia, key=lambda zona: referencia[zona]["total"], reverse=True)
sectores = sorted({
    int(sector) for zona in referencia.values() for sector in zona["sectores"]
})

tabla = pd.DataFrame(
    [
        {
            "zona": zona,
            "sector": sector,
            "casos": seleccion["zonas"][zona]["sectores"].get(str(sector), 0)
            if str(sector) in referencia[zona]["sectores"] else None,
        }
        for zona in zonas
        for sector in sectores
    ]
)
tabla["detalle"] = tabla["casos"].map(
    lambda casos: str(int(casos)) if pd.notna(casos) else "Sin registros"
)

st.metric("Casos con zona y sector", f'{seleccion["ubicados"]:,}'.replace(",", " "))
st.subheader("Casos por zona y sector")
maximo = max(max(zona["sectores"].values()) for zona in referencia.values())
base = alt.Chart(tabla).encode(
    x=alt.X("sector:O", sort=sectores, title="Sector", axis=alt.Axis(labelAngle=0)),
    y=alt.Y("zona:N", sort=zonas, title="Zona"),
    tooltip=[
        alt.Tooltip("zona:N", title="Zona"),
        alt.Tooltip("sector:O", title="Sector"),
        alt.Tooltip("detalle:N", title="Casos"),
    ],
)
fondo = base.mark_rect(color="#e5e7eb", cornerRadius=3)
celdas = base.transform_filter("isValid(datum.casos)").mark_rect(
    cornerRadius=3, cursor="crosshair"
).encode(
    color=alt.Color(
        "casos:Q",
        title="Casos",
        scale=alt.Scale(scheme="blues", domain=[0, maximo]),
        legend=alt.Legend(orient="bottom", gradientLength=100, tickCount=3),
    )
)
etiquetas = base.transform_filter("isValid(datum.casos)").mark_text(
    fontSize=13, fontWeight="bold", cursor="crosshair"
).encode(
    text=alt.Text("casos:Q", format="d"),
    color=alt.condition(alt.datum.casos >= maximo * 0.55, alt.value("white"), alt.value("#142c46")),
)
st.altair_chart((fondo + celdas + etiquetas).properties(height=280), width="stretch")
st.caption("El gris indica combinaciones de zona y sector sin registros en el conjunto completo.")

st.subheader("Casos por zona")
por_zona = pd.Series(
    {zona: seleccion["zonas"][zona]["total"] for zona in zonas}, name="Casos"
)
st.bar_chart(por_zona, horizontal=True, sort=False)
st.caption("Incluye casos con zona y sector.")

st.subheader("Casos por mes")
meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio"]
por_mes = pd.Series(seleccion["meses"], index=meses, name="Casos")
st.bar_chart(por_mes, sort=False)
st.caption("Incluye casos con fecha aunque carezcan de zona o sector.")
