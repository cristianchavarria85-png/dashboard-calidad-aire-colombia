import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# ------------------------------------------------------------
# Configuración general
# ------------------------------------------------------------
st.set_page_config(
    page_title="Calidad del Aire en Colombia",
    page_icon="🌫️",
    layout="wide"
)
sns.set_theme(style="whitegrid")


# ------------------------------------------------------------
# Carga y preparación de los datos
# ------------------------------------------------------------
@st.cache_data
def cargar_datos():
    datos = pd.read_csv("dataset.csv", encoding="utf-8-sig", low_memory=False)

    datos["Promedio"] = pd.to_numeric(datos["Promedio"], errors="coerce")
    datos["Año"] = pd.to_numeric(
        datos["Año"].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

    if "Tiempo de exposición (horas)" in datos.columns:
        datos["Tiempo de exposición (horas)"] = pd.to_numeric(
            datos["Tiempo de exposición (horas)"], errors="coerce"
        )

    return datos


try:
    df = cargar_datos()
except Exception as error:
    st.error(
        "No fue posible cargar dataset.csv. Verifica que esté en la misma "
        "carpeta que app.py y que tenga el nombre correcto."
    )
    st.exception(error)
    st.stop()


columnas_requeridas = ["Variable", "Promedio", "Año", "Tipo de Estación"]
faltantes = [col for col in columnas_requeridas if col not in df.columns]
if faltantes:
    st.error(f"Faltan columnas necesarias en el CSV: {', '.join(faltantes)}")
    st.stop()

# Se analiza PM10 y se conservan los promedios faltantes como datos ausentes.
df_pm10 = df[
    df["Variable"].astype(str).str.strip().str.upper() == "PM10"
].copy()
df_pm10 = df_pm10.dropna(subset=["Año"])
df_pm10["Año"] = df_pm10["Año"].astype(int)

if df_pm10.empty:
    st.warning("No se encontraron registros de PM10 con año válido.")
    st.stop()


# ------------------------------------------------------------
# Título y descripción
# ------------------------------------------------------------
st.title("Calidad del Aire en Colombia")
st.subheader("Análisis interactivo del promedio anual de PM10")
st.write(
    "Este tablero explora los registros históricos de PM10 en Colombia, "
    "su comportamiento a través de los años y las diferencias entre tipos "
    "de estación de monitoreo. Los resultados cambian según los filtros."
)


# ------------------------------------------------------------
# Filtros interactivos
# ------------------------------------------------------------
st.sidebar.header("Filtros")

anios = sorted(df_pm10["Año"].unique().tolist())
rango_anios = st.sidebar.slider(
    "Selecciona el rango de años",
    min_value=int(min(anios)),
    max_value=int(max(anios)),
    value=(int(min(anios)), int(max(anios))),
    step=1
)

col_departamento = "Nombre del Departamento"
if col_departamento in df_pm10.columns:
    departamentos = sorted(
        df_pm10[col_departamento].dropna().astype(str).unique().tolist()
    )
    seleccion_departamentos = st.sidebar.multiselect(
        "Departamento",
        options=departamentos,
        default=[],
        help="Si no seleccionas departamentos, se incluyen todos."
    )
else:
    seleccion_departamentos = []

df_filtrado = df_pm10[
    df_pm10["Año"].between(rango_anios[0], rango_anios[1])
].copy()

if seleccion_departamentos and col_departamento in df_filtrado.columns:
    df_filtrado = df_filtrado[
        df_filtrado[col_departamento].astype(str).isin(seleccion_departamentos)
    ]

if df_filtrado.empty:
    st.warning("No hay registros que coincidan con los filtros seleccionados.")
    st.stop()

datos_validos = df_filtrado.dropna(subset=["Promedio"]).copy()


# ------------------------------------------------------------
# Exploración de datos: métricas y tabla filtrada
# ------------------------------------------------------------
st.header("Exploración de datos")
st.write(
    "Los siguientes indicadores y la tabla corresponden únicamente a los "
    "registros que cumplen los filtros seleccionados."
)

media_pm10 = datos_validos["Promedio"].mean()
desviacion_pm10 = datos_validos["Promedio"].std()
conteo_registros = len(df_filtrado)

m1, m2, m3 = st.columns(3)
m1.metric(
    "Media del promedio de PM10",
    f"{media_pm10:.2f}" if pd.notna(media_pm10) else "Sin datos"
)
m2.metric(
    "Desviación estándar",
    f"{desviacion_pm10:.2f}" if pd.notna(desviacion_pm10) else "Sin datos"
)
m3.metric("Conteo de registros", f"{conteo_registros:,}")

st.caption(
    f"Registros con promedio válido: {len(datos_validos):,}. "
    "Los valores faltantes de Promedio no se reemplazan por cero."
)

st.subheader("Tabla de registros filtrados")
st.dataframe(
    df_filtrado,
    use_container_width=True,
    hide_index=True
)


# ------------------------------------------------------------
# Visualizaciones principales (cuatro gráficos de la Tarea 3)
# ------------------------------------------------------------
st.divider()
st.header("Visualizaciones")

# 1. Distribución y valores atípicos
st.subheader("1. Distribución de las concentraciones de PM10")
if not datos_validos.empty:
    fig, ax = plt.subplots(figsize=(10, 4.5))
    sns.boxplot(data=datos_validos, y="Promedio", color="skyblue", ax=ax)
    ax.set_title("Cómo se distribuyen los promedios de PM10")
    ax.set_ylabel("Promedio de PM10")
    ax.set_xlabel("")
    st.pyplot(fig)
    plt.close(fig)
    st.write(
        "La caja representa el grupo central de mediciones. Los puntos que "
        "aparecen alejados muestran registros con concentraciones especialmente "
        "altas frente a la mayoría."
    )
else:
    st.info("No hay promedios válidos para mostrar la distribución.")

# 2. Promedio frente a tiempo de exposición
st.subheader("2. Concentración de PM10 según el tiempo de exposición")
col_exposicion = "Tiempo de exposición (horas)"
if col_exposicion in df_filtrado.columns:
    datos_disp = df_filtrado.dropna(subset=["Promedio", col_exposicion])
    if not datos_disp.empty:
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.scatterplot(
            data=datos_disp,
            x="Promedio",
            y=col_exposicion,
            alpha=0.55,
            color="darkblue",
            ax=ax
        )
        ax.set_title("Promedio de PM10 para cada tiempo de exposición")
        ax.set_xlabel("Promedio de PM10")
        ax.set_ylabel("Tiempo de exposición (horas)")
        st.pyplot(fig)
        plt.close(fig)
        st.write(
            "Los puntos permiten comparar las concentraciones registradas para "
            "los distintos tiempos de exposición. En estos datos predominan "
            "registros de 1 y 24 horas; por eso se interpreta como una comparación "
            "entre grupos y no como una relación continua."
        )
    else:
        st.info("No hay datos completos para mostrar esta comparación.")
else:
    st.info(f"No se encontró la columna '{col_exposicion}'.")

# 3. Tendencia anual
st.subheader("3. Evolución anual del promedio de PM10")
datos_tendencia = (
    datos_validos.groupby("Año", as_index=False)["Promedio"]
    .mean()
    .sort_values("Año")
)
if not datos_tendencia.empty:
    fig, ax = plt.subplots(figsize=(11, 5))
    sns.lineplot(
        data=datos_tendencia,
        x="Año",
        y="Promedio",
        marker="o",
        color="darkgreen",
        ax=ax
    )
    ax.set_title("Cómo ha cambiado el promedio de PM10 con los años")
    ax.set_xlabel("Año")
    ax.set_ylabel("Promedio de PM10")
    ax.tick_params(axis="x", rotation=45)
    st.pyplot(fig)
    plt.close(fig)
    st.write(
        "La línea permite identificar los años en los que el promedio aumentó "
        "o disminuyó. La tendencia describe los registros disponibles y no "
        "demuestra por sí sola las causas de los cambios."
    )
else:
    st.info("No hay datos válidos para calcular la tendencia anual.")

# 4. Comparación por año y tipo de estación
st.subheader("4. Promedio de PM10 por año y tipo de estación")
datos_tipo = df_filtrado.dropna(subset=["Promedio", "Tipo de Estación"])
if not datos_tipo.empty:
    resumen_tipo = (
        datos_tipo.groupby(["Año", "Tipo de Estación"], as_index=False)["Promedio"]
        .mean()
    )
    fig, ax = plt.subplots(figsize=(12, 5))
    sns.barplot(
        data=resumen_tipo,
        x="Año",
        y="Promedio",
        hue="Tipo de Estación",
        palette="viridis",
        ax=ax
    )
    ax.set_title("Comparación de PM10 entre tipos de estación")
    ax.set_xlabel("Año")
    ax.set_ylabel("Promedio de PM10")
    ax.tick_params(axis="x", rotation=45)
    ax.legend(title="Tipo de estación")
    st.pyplot(fig)
    plt.close(fig)
    st.write(
        "Las barras comparan los promedios anuales de las estaciones fijas e "
        "indicativas, cuando existen registros para ambos tipos."
    )
else:
    st.info("No hay datos suficientes para comparar los tipos de estación.")


# ------------------------------------------------------------
# Validación estadística: prueba t de Welch
# ------------------------------------------------------------
st.divider()
st.header("Validación estadística")
st.write(
    "Se compara el promedio de PM10 entre los dos tipos de estación mediante "
    "la prueba t de Welch. El resultado se calcula nuevamente con los filtros "
    "activos, por lo que puede cambiar al seleccionar otros años o departamentos."
)

datos_test = df_filtrado.dropna(
    subset=["Promedio", "Tipo de Estación"]
).copy()
grupos_ordenados = list(datos_test.groupby("Tipo de Estación"))

if len(grupos_ordenados) == 2 and all(len(g[1]) > 1 for g in grupos_ordenados):
    nombre_a, grupo_a = grupos_ordenados[0]
    nombre_b, grupo_b = grupos_ordenados[1]

    resultado = stats.ttest_ind(
        grupo_a["Promedio"].values,
        grupo_b["Promedio"].values,
        equal_var=False,
        nan_policy="omit"
    )

    media_a = grupo_a["Promedio"].mean()
    media_b = grupo_b["Promedio"].mean()

    t1, t2 = st.columns(2)
    t1.metric(f"Promedio: {nombre_a}", f"{media_a:.2f}")
    t2.metric(f"Promedio: {nombre_b}", f"{media_b:.2f}")

    st.write(f"**Valor p:** {resultado.pvalue:.6g}")

    if resultado.pvalue < 0.05:
        st.success(
            f"En los datos seleccionados, la diferencia entre los promedios de "
            f"{nombre_a} y {nombre_b} es suficientemente clara como para considerar "
            "que no se explica fácilmente por variaciones aleatorias. Esto no "
            "significa que el tipo de estación sea la causa de la diferencia."
        )
    else:
        st.info(
            f"Con los datos seleccionados, no se encontró evidencia suficiente "
            f"para afirmar que los promedios de {nombre_a} y {nombre_b} sean "
            "diferentes. Esto no demuestra que ambos promedios sean idénticos."
        )
else:
    st.info(
        "Para realizar esta comparación se necesitan exactamente dos tipos "
        "de estación y al menos dos registros válidos en cada grupo. Modifica "
        "los filtros para intentar nuevamente."
    )


# ------------------------------------------------------------
# Hallazgos y narrativa para audiencia no técnica
# ------------------------------------------------------------
st.divider()
st.header("Hallazgos: ¿qué nos dicen los datos?")

if not datos_validos.empty:
    promedio_global = datos_validos["Promedio"].mean()
    desviacion_global = datos_validos["Promedio"].std()

    if not datos_tendencia.empty:
        primer_anio = int(datos_tendencia.iloc[0]["Año"])
        ultimo_anio = int(datos_tendencia.iloc[-1]["Año"])
        promedio_inicial = datos_tendencia.iloc[0]["Promedio"]
        promedio_final = datos_tendencia.iloc[-1]["Promedio"]
        cambio = promedio_final - promedio_inicial
        if cambio < 0:
            resumen_cambio = (
                f"Entre {primer_anio} y {ultimo_anio}, el promedio anual pasó de "
                f"{promedio_inicial:.2f} a {promedio_final:.2f}, lo que representa "
                f"una disminución de {abs(cambio):.2f} unidades."
            )
        elif cambio > 0:
            resumen_cambio = (
                f"Entre {primer_anio} y {ultimo_anio}, el promedio anual pasó de "
                f"{promedio_inicial:.2f} a {promedio_final:.2f}, lo que representa "
                f"un aumento de {cambio:.2f} unidades."
            )
        else:
            resumen_cambio = (
                f"Entre {primer_anio} y {ultimo_anio}, el promedio anual se mantuvo "
                f"en torno a {promedio_inicial:.2f}."
            )
    else:
        resumen_cambio = (
            "Con los filtros actuales no hay suficientes años con datos válidos "
            "para comparar el inicio y el final del periodo."
        )

    if not datos_tipo.empty:
        medias_tipo = (
            datos_tipo.groupby("Tipo de Estación")["Promedio"].mean().sort_values()
        )
        if len(medias_tipo) >= 2:
            tipo_menor = medias_tipo.index[0]
            tipo_mayor = medias_tipo.index[-1]
            diferencia_tipos = medias_tipo.iloc[-1] - medias_tipo.iloc[0]
            resumen_tipos = (
                f"En el periodo seleccionado, el promedio más alto corresponde "
                f"a estaciones {tipo_mayor} ({medias_tipo.iloc[-1]:.2f}) y el más "
                f"bajo a estaciones {tipo_menor} ({medias_tipo.iloc[0]:.2f}); "
                f"la diferencia es de {diferencia_tipos:.2f} unidades."
            )
        else:
            resumen_tipos = (
                "Los filtros actuales muestran información de un solo tipo de "
                "estación, por lo que no es posible comparar ambos grupos."
            )
    else:
        resumen_tipos = "No hay datos suficientes para comparar tipos de estación."

    st.subheader("¿Qué analicé?")
    st.write(
        f"Analicé el conjunto de datos Calidad del Aire en Colombia (Promedio "
        f"Anual), concentrándome en los registros de PM10. Estos registros reúnen "
        f"mediciones de distintas estaciones y años. El tablero permite consultar "
        f"{len(df_filtrado):,} registros según el periodo y los departamentos "
        f"seleccionados. Para los cálculos se utilizaron {len(datos_validos):,} "
        f"registros con un promedio disponible."
    )

    st.subheader("¿Qué encontré?")
    st.write(
        f"El promedio de PM10 para la selección actual es {promedio_global:.2f}. "
        f"La desviación estándar es {desviacion_global:.2f}, lo que indica cuánto "
        f"varían las mediciones alrededor del promedio. {resumen_cambio} "
        f"{resumen_tipos} También se observan registros con concentraciones "
        f"considerablemente superiores a la mayoría."
    )

    st.subheader("¿Qué significa?")
    st.write(
        "Estos resultados muestran que la calidad del aire no presenta el mismo "
        "comportamiento en todos los años ni en todos los lugares monitoreados. "
        "Las diferencias entre estaciones pueden estar relacionadas con el lugar "
        "de medición, las condiciones del entorno y la cobertura del monitoreo. "
        "Los valores extremos merecen atención porque señalan episodios o lugares "
        "con concentraciones elevadas. Los datos describen patrones, pero no "
        "permiten atribuir por sí solos sus causas."
    )

    st.subheader("¿Qué se recomendaría?")
    st.write(
        "Se recomienda mantener y fortalecer el seguimiento de PM10, revisar con "
        "mayor detalle las estaciones y zonas que registran valores elevados, y "
        "comparar los resultados con información adicional sobre meteorología, "
        "tráfico y actividad industrial antes de definir medidas. También conviene "
        "mejorar la continuidad y la calidad de los registros para que las "
        "comparaciones entre años y estaciones sean más confiables. Las decisiones "
        "deben apoyarse en varias fuentes de información y no en un único indicador."
    )

    st.subheader("Dos tendencias importantes")
    col_n1, col_n2 = st.columns(2)

    with col_n1:
        st.markdown("**Cambio del promedio anual de PM10**")
        if not datos_tendencia.empty:
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.lineplot(
                data=datos_tendencia,
                x="Año",
                y="Promedio",
                marker="o",
                color="darkgreen",
                ax=ax
            )
            ax.set_xlabel("Año")
            ax.set_ylabel("Promedio de PM10")
            ax.set_title("Evolución de las concentraciones")
            ax.tick_params(axis="x", rotation=45)
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        else:
            st.info("No hay datos suficientes para esta visualización.")

    with col_n2:
        st.markdown("**Diferencias entre tipos de estación**")
        if not datos_tipo.empty:
            fig, ax = plt.subplots(figsize=(7, 4))
            sns.barplot(
                data=datos_tipo,
                x="Tipo de Estación",
                y="Promedio",
                estimator="mean",
                errorbar=None,
                color="steelblue",
                ax=ax
            )
            ax.set_xlabel("Tipo de estación")
            ax.set_ylabel("Promedio de PM10")
            ax.set_title("Promedio según tipo de estación")
            st.pyplot(fig, use_container_width=True)
            plt.close(fig)
        else:
            st.info("No hay datos suficientes para esta visualización.")
else:
    st.info(
        "No hay promedios válidos con los filtros seleccionados. "
        "Amplía el rango de años o cambia los departamentos."
    )


# ------------------------------------------------------------
# Fuente
# ------------------------------------------------------------
st.divider()
st.caption(
    "Fuente: conjunto de datos Calidad del Aire en Colombia (Promedio Anual). "
    "Los indicadores, gráficos y resultados estadísticos se actualizan con "
    "los filtros seleccionados."
)
