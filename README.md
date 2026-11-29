# Calidad del aire en Colombia – Dashboard interactivo

## Descripción del proyecto

Este proyecto presenta un dashboard interactivo para explorar los datos de calidad del aire en Colombia, utilizando el conjunto de datos **Calidad del Aire en Colombia (Promedio Anual)**, obtenido de fuentes oficiales de datos abiertos. El conjunto original utilizado en el análisis exploratorio contiene 30.665 registros y 28 columnas.

El análisis se desarrolló mediante técnicas de exploración de datos (EDA) con Python. Se estudiaron variables relacionadas con los contaminantes atmosféricos, sus promedios, su distribución y su comportamiento a través del tiempo. Posteriormente, los resultados se integraron en una aplicación desarrollada con Streamlit, dirigida a usuarios que requieren consultar e interpretar la información de manera sencilla.

## Dashboard publicado

**Enlace de acceso:**  
https://dashboard-calidad-aire-colombia-csqyvfdnlx7wzgrwyvekbk.streamlit.app/

## Captura del dashboard

![Dashboard de calidad del aire en Colombia](captura_dashboard.png)

## Principales hallazgos del análisis exploratorio

1. El promedio de PM10 fue aproximadamente 37,20, mientras que el promedio de PM2.5 fue 16,84.
2. Se identificó una correlación positiva de 0,786 entre las variables promedio y suma.
3. Mediante el método del rango intercuartílico (IQR) se identificaron 170 valores atípicos para PM10, con un límite superior de 72,0.
4. La evolución anual de PM10 presentó una tendencia general descendente durante el periodo 2011-2025, con el valor más bajo registrado en 2025.

## Tecnologías utilizadas

- Python
- Pandas
- Matplotlib
- SciPy
- Streamlit

## Instalación y ejecución local

1. Descargar o clonar este repositorio.
2. Abrir una terminal en la carpeta del proyecto.
3. Instalar las librerías necesarias:

   `pip install -r requirements.txt`

4. Ejecutar la aplicación:

   `streamlit run app.py`

5. Abrir en el navegador la dirección local indicada por Streamlit, normalmente `http://localhost:8501`.

## Información académica

- **Estudiante:** Yazmin Campo
- **Curso:** Programación para el análisis de datos
- **Código del curso:** 203008069
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD)
- **Fecha:** 28 de noviembre de 2026
