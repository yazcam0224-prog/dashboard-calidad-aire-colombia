import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import ttest_ind

st.set_page_config(
    page_title="Calidad del aire en Colombia",
    page_icon="🌎",
    layout="wide"
)

@st.cache_data
def cargar_datos():
    datos = pd.read_csv("dataset.csv", low_memory=False)

    # Convierte a valores numéricos las columnas utilizadas en el dashboard.
    columnas_numericas = [
        "Promedio", "Suma", "Año", "No. de datos",
        "Representatividad Temporal", "Excedencias limite actual",
        "Porcentaje excedencias limite actual", "Mediana", "Percentil 98",
        "Máximo", "Mínimo", "Días de excedencias"
    ]
    for columna in columnas_numericas:
        if columna in datos.columns:
            valores = datos[columna].astype(str).str.replace(",", "", regex=False)
            datos[columna] = pd.to_numeric(valores, errors="coerce")

    datos["Variable"] = datos["Variable"].astype(str)
    return datos


df = cargar_datos()
columnas_requeridas = [
    "Variable",
    "Promedio",
    "Suma",
    "Año",
    "Tipo de Estación"
]

faltantes = [
    columna for columna in columnas_requeridas
    if columna not in df.columns
]

if faltantes:
    st.error(
        f"El archivo no contiene las columnas requeridas: {', '.join(faltantes)}"
    )
    st.stop()

st.title("Calidad del aire en Colombia")
st.subheader("Exploración interactiva de los registros de calidad del aire")
st.write(
    "Este tablero presenta información del conjunto **Calidad del Aire en Colombia "
    "(Promedio Anual)**. Permite explorar los registros por variable y por nivel "
    "de promedio, consultar indicadores y revisar algunos resultados del análisis."
)

# -------------------- Filtros --------------------
st.sidebar.header("Filtros de exploración")
variables = sorted(df["Variable"].dropna().unique().tolist())
variable_seleccionada = st.sidebar.selectbox(
    "Selecciona la variable de calidad del aire o meteorológica:",
    variables,
    index=variables.index("PM10") if "PM10" in variables else 0
)

base_variable = df[df["Variable"] == variable_seleccionada].copy()
base_variable["Promedio"] = pd.to_numeric(base_variable["Promedio"], errors="coerce")
valores_promedio = base_variable["Promedio"].dropna()

if valores_promedio.empty:
    st.warning("No hay valores numéricos de promedio para la variable seleccionada.")
    st.stop()

minimo = float(valores_promedio.min())
maximo = float(valores_promedio.max())
if minimo == maximo:
    rango_promedio = (minimo, maximo)
else:
    rango_promedio = st.sidebar.slider(
        "Rango del promedio:",
        min_value=minimo,
        max_value=maximo,
        value=(minimo, maximo)
    )

# Filtro categórico adicional para el tipo de estación.
tipos = ["Todos"] + sorted(base_variable["Tipo de Estación"].dropna().astype(str).unique().tolist())
tipo_seleccionado = st.sidebar.selectbox("Tipo de estación:", tipos)

filtrado = base_variable[
    base_variable["Promedio"].between(rango_promedio[0], rango_promedio[1])
].copy()
if tipo_seleccionado != "Todos":
    filtrado = filtrado[filtrado["Tipo de Estación"].astype(str) == tipo_seleccionado]
if filtrado.empty:
    st.warning(
        "No se encontraron registros con los filtros seleccionados. "
        "Modifique los criterios de búsqueda."
    )
    st.stop()

# -------------------- Exploración de datos --------------------
st.header("1. Exploración de datos")
st.caption("Los indicadores y la tabla responden a los filtros seleccionados en el panel lateral.")

col1, col2, col3 = st.columns(3)
media = filtrado["Promedio"].mean()
desviacion = filtrado["Promedio"].std()
conteo = len(filtrado)
col1.metric("Promedio general", f"{media:,.2f}" if pd.notna(media) else "Sin datos")
col2.metric("Desviación estándar", f"{desviacion:,.2f}" if pd.notna(desviacion) else "Sin datos")
col3.metric("Registros filtrados", f"{conteo:,}")

columnas_tabla = [
    "Año", "Variable", "Promedio", "Suma", "Estación",
    "Nombre del Municipio", "Nombre del Departamento", "Tipo de Estación"
]
columnas_tabla = [c for c in columnas_tabla if c in filtrado.columns]
st.dataframe(
    filtrado[columnas_tabla],
    width="stretch",
    hide_index=True
)
# -------------------- Visualizaciones --------------------
st.header("2. Visualizaciones")

col_graf1, col_graf2 = st.columns(2)
with col_graf1:
    st.subheader("Distribución de los promedios")
    fig, ax = plt.subplots()
    ax.hist(filtrado["Promedio"].dropna(), bins=20, edgecolor="black")
    ax.set_xlabel("Promedio")
    ax.set_ylabel("Cantidad de registros")
    ax.set_title(f"Distribución de {variable_seleccionada}")
    st.pyplot(fig)
    plt.close(fig)

with col_graf2:
    st.subheader("Relación entre promedio y suma")
    datos_dispersion = filtrado.dropna(subset=["Promedio", "Suma"])
    fig, ax = plt.subplots()
    ax.scatter(datos_dispersion["Promedio"], datos_dispersion["Suma"], alpha=0.55)
    ax.set_xlabel("Promedio")
    ax.set_ylabel("Suma")
    ax.set_title("Promedio frente a suma")
    st.pyplot(fig)
    plt.close(fig)

st.subheader("Evolución anual del promedio")
datos_anuales = filtrado.dropna(subset=["Año", "Promedio"]).groupby("Año", as_index=False)["Promedio"].mean()
if not datos_anuales.empty:
    fig, ax = plt.subplots()
    ax.plot(datos_anuales["Año"], datos_anuales["Promedio"], marker="o")
    ax.set_xlabel("Año")
    ax.set_ylabel("Promedio anual")
    ax.set_title(f"Promedio anual de {variable_seleccionada}")
    ax.grid(True, alpha=0.3)
    st.pyplot(fig)
    plt.close(fig)
else:
    st.info("No hay suficientes datos para mostrar la evolución anual con estos filtros.")

# -------------------- Validación estadística --------------------
st.header("3. Validación estadística")
st.write("Comparación de los promedios registrados para PM10 y PM2.5 mediante una prueba t de Welch.")
pm10 = df.loc[df["Variable"] == "PM10", "Promedio"].dropna()
pm25 = df.loc[df["Variable"] == "PM2.5", "Promedio"].dropna()

if len(pm10) > 1 and len(pm25) > 1:
    resultado = ttest_ind(pm10, pm25, equal_var=False)
    p_valor = resultado.pvalue
    st.write(f"- Promedio de PM10: **{pm10.mean():.2f}**")
    st.write(f"- Promedio de PM2.5: **{pm25.mean():.2f}**")
    st.write(f"- Estadístico t: **{resultado.statistic:.2f}**")
    st.write(f"- Valor p: **{'< 0.001' if p_valor < 0.001 else f'{p_valor:.4f}'}**")
    if p_valor < 0.05:
        st.success(
            "La prueba identifica una diferencia estadísticamente significativa entre "
            "los promedios registrados de PM10 y PM2.5. Esto describe una diferencia "
            "en los datos analizados; no demuestra que una variable cause la otra."
        )
    else:
        st.info("La prueba no encontró evidencia suficiente de una diferencia estadísticamente significativa.")
else:
    st.warning("No hay suficientes registros de PM10 y PM2.5 para realizar la comparación.")

# -------------------- Hallazgos --------------------
st.header("4. Hallazgos y recomendaciones")

st.subheader("Hallazgos del análisis")

st.write(
    "El análisis de los promedios anuales de calidad del aire en Colombia muestra "
    "que las mediciones de PM10 presentan, en conjunto, valores promedio superiores "
    "a los de PM2.5. La prueba estadística aplicada encontró una diferencia significativa "
    "entre los promedios registrados de estos dos contaminantes. Además, la relación "
    "entre las columnas Promedio y Suma fue positiva en el conjunto de datos, lo que "
    "indica que los registros con mayores promedios tienden también a presentar sumas "
    "mayores. Esta relación no significa que una variable cause la otra."
)

st.write(
    "Al revisar la evolución anual de PM10, el promedio general de los registros "
    "disminuyó desde aproximadamente 42.7 en 2011 hasta 30.8 en 2024. Este comportamiento "
    "sugiere una reducción en los valores promedio observados en el conjunto analizado; "
    "sin embargo, no permite afirmar por sí solo que la calidad del aire haya mejorado "
    "en todos los municipios o estaciones, porque la cantidad y representatividad de los "
    "registros pueden variar entre años."
)

st.subheader("Recomendaciones")

st.write(
    "Se recomienda priorizar la revisión de las estaciones y los periodos que presentan "
    "promedios más altos, verificar la continuidad y representatividad de las mediciones "
    "y mantener un seguimiento periódico de PM10 y PM2.5. Para tomar decisiones locales, "
    "es importante complementar estos resultados con información específica de cada "
    "municipio y estación de monitoreo."
)

with st.expander("Acerca de los datos"):
    st.write(
        f"El archivo contiene {len(df):,} registros y {len(df.columns)} columnas. "
        "Los resultados se calculan a partir del archivo dataset.csv incluido en el repositorio. "
        "Los promedios y comparaciones describen los registros disponibles y no deben "
        "interpretarse como evidencia de causalidad."
    )