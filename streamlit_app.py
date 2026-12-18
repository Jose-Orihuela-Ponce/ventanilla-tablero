import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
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

tabla = pd.DataFrame(index=zonas, columns=sectores, dtype=float)
for zona in zonas:
    detalle = seleccion["zonas"][zona]["sectores"]
    for sector in referencia[zona]["sectores"]:
        tabla.at[zona, int(sector)] = detalle.get(sector, 0)

st.metric("Casos únicos con zona y sector", f'{seleccion["ubicados"]:,}'.replace(",", " "))
st.subheader("Casos por zona y sector")
fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
ax.set_facecolor("#ededed")
sns.heatmap(
    tabla, ax=ax, cmap="Blues", vmin=0,
    vmax=max(max(zona["sectores"].values()) for zona in referencia.values()),
    annot=True, fmt=".0f", linewidths=0.5, cbar_kws={"label": "Casos únicos"},
)
ax.set(xlabel="Sector", ylabel="Zona")
ax.tick_params(axis="both", labelrotation=0)
st.pyplot(fig)
plt.close(fig)
st.caption("El gris indica combinaciones de zona y sector sin registros en el conjunto completo.")

st.subheader("Casos por zona")
por_zona = pd.Series(
    {zona: seleccion["zonas"][zona]["total"] for zona in zonas}, name="Casos únicos"
)
st.bar_chart(por_zona, horizontal=True, sort=False)
st.caption("Incluye casos con zona y sector.")

st.subheader("Casos por mes")
meses = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio"]
por_mes = pd.Series(seleccion["meses"], index=meses, name="Casos únicos")
st.bar_chart(por_mes, sort=False)
st.caption("Incluye casos con fecha aunque carezcan de zona o sector.")
