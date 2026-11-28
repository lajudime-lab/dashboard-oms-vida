# Esperanza de Vida Global (OMS 2000–2015) — Dashboard Interactivo

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)]([PEGA_AQUI_TU_LINK_DE_STREAMLIT_COMMUNITY_CLOUD])

## Descripción del proyecto
Este proyecto presenta un dashboard interactivo desarrollado en **Streamlit** a partir del análisis exploratorio de datos (**EDA**) realizado en la Tarea 3 sobre el dataset **WHO Life Expectancy** (disponible en Kaggle), que cubre registros de países entre los años **2000 y 2015**.

El objetivo del tablero es facilitar la exploración visual y estadística de los factores asociados a la esperanza de vida —como el nivel de desarrollo, los años de escolaridad, los recursos económicos y la mortalidad—, permitiendo filtrar la información de manera dinámica para distintos públicos.

Contar con una vista interactiva ayuda a transformar resultados técnicos en lecturas claras sobre desigualdades estructurales, tendencias históricas y casos críticos, apoyando la interpretación de los hallazgos sin depender exclusivamente de un cuaderno estático.

## Vista previa del dashboard
![Dashboard Esperanza de Vida Global](dashboard_preview.png)

> **Enlace en vivo (Streamlit Community Cloud):** [https://dashboard-oms-vida-5hf9py9muotyolvewjr6l8.streamlit.app](https://dashboard-oms-vida-5hf9py9muotyolvewjr6l8.streamlit.app)

## Hallazgos principales del EDA
* **Tendencia al alza con brecha de desarrollo:** Entre 2000 y 2015 la esperanza de vida promedio crece de forma sostenida, pero persiste una diferencia marcada entre países *Developed* (~79.2 años) y *Developing* (~67.1 años), respaldada por la prueba estadística.
* **Sesgo hacia valores bajos en casos críticos:** La mediana global (72.10 años) supera a la media (69.22 años) debido a valores atípicos inferiores asociados a conflictos, epidemias o desastres.
* **Peso de la escolaridad y los recursos:** La escolaridad (*Schooling*) y el índice de composición de ingresos y recursos muestran correlaciones positivas fuertes con la esperanza de vida.
* **Impacto de mortalidad adulta y VIH/SIDA:** Variables como la mortalidad adulta y el VIH/SIDA presentan asociaciones negativas relevantes con la longevidad.

## Instalación y ejecución local

1. **Clonar o descargar el proyecto** y ubicarte en la carpeta raíz:
   ```bash
   cd dashboard-oms-vida
