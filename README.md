# Dashboard interactivo: Calidad del Aire en Colombia

## Descripción del proyecto

Este proyecto consiste en el desarrollo de un dashboard interactivo para explorar y analizar la calidad del aire en Colombia, tomando como variable principal la concentración promedio anual de material particulado PM10. Su propósito es facilitar la comprensión de los datos mediante indicadores, filtros y visualizaciones que permitan identificar comportamientos, tendencias y diferencias en los registros de calidad del aire.

Para el análisis se utilizó el dataset **Calidad del Aire en Colombia (Promedio Anual)**, que contiene información de estaciones de monitoreo, ubicación geográfica, años de medición, variables ambientales y concentraciones registradas. Se seleccionó esta fuente porque permite estudiar el comportamiento histórico del PM10 y comparar los resultados según el año, el departamento y el tipo de estación.

El dashboard fue desarrollado con Python y Streamlit, incorporando filtros interactivos, métricas estadísticas, gráficos y una sección de validación estadística. Está dirigido tanto a usuarios técnicos como a personas que necesitan consultar e interpretar los resultados sin conocimientos especializados en programación o estadística.

## Dashboard publicado

**Enlace de acceso:** [Consultar dashboard en Streamlit Community Cloud](https://dashboard-calidad-aire-colombia-g6suuec3eqwjwhgmhakwhu.streamlit.app/)



## Hallazgos principales del análisis exploratorio

- **Tendencia anual:** se observa una disminución del promedio de PM10 a lo largo del periodo analizado. En los primeros años los valores se encontraban alrededor de 43–45, mientras que en 2025 se aproximan a 27.
- **Distribución de los datos:** la mayor concentración de registros se encuentra en valores intermedios, aunque se identifican observaciones atípicas que presentan concentraciones considerablemente superiores.
- **Valores extremos:** el diagrama de caja evidencia registros que superan ampliamente el comportamiento central de los datos, por lo que es importante considerarlos al interpretar los resultados.
- **Tiempo de exposición:** los registros se agrupan principalmente en dos niveles de exposición, de 1 y 24 horas. Por esta razón, la relación con el promedio de PM10 debe interpretarse teniendo en cuenta esas categorías.
- **Tipo de estación:** se observan diferencias entre los promedios registrados por estaciones fijas e indicativas, lo que resalta la importancia de considerar el tipo de estación al comparar las mediciones.

## Tecnologías utilizadas

- Python.
- Streamlit.
- Pandas.
- Matplotlib.
- Seaborn.
- SciPy.
- GitHub.
- Streamlit Community Cloud.

## Estructura del repositorio

```text
dashboard-calidad-aire-colombia/
│
├── app.py
├── dataset.csv
├── requirements.txt
├── dashboard.png
└── README.md
```

## Instalación y ejecución local

Para ejecutar el proyecto en un equipo local, sigue estos pasos:

**1. Clonar el repositorio**

```bash
git clone https://github.com/cristianchavarria85-png/dashboard-calidad-aire-colombia.git
```

**2. Ingresar a la carpeta del proyecto**

```bash
cd dashboard-calidad-aire-colombia
```

**3. Crear un entorno virtual**

```bash
python -m venv .venv
```

**4. Activar el entorno virtual**

En Windows:

```bash
.venv\Scripts\activate
```

**5. Instalar las dependencias**

```bash
python -m pip install -r requirements.txt
```

**6. Ejecutar el dashboard**

```bash
python -m streamlit run app.py
```

**7. Abrir la aplicación**

Streamlit mostrará una dirección local, normalmente:

```text
http://localhost:8501
```

Abre esa dirección en el navegador para utilizar el dashboard.

## Información académica

- **Estudiante:** Cristian Camilo Chavarria Uribe
- **Curso:** Programación para el análisis de datos
- **Universidad:** Universidad Nacional Abierta y a Distancia
- **Fecha:** diciembre de 2026

---

**Proyecto académico:** análisis exploratorio de datos y desarrollo de un dashboard interactivo sobre la calidad del aire en Colombia.
