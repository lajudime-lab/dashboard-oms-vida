
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import MinMaxScaler, StandardScaler
import streamlit as st

st.set_page_config(
    page_title="Esperanza de Vida Global (OMS 2000–2015) | Dashboard Ejecutivo",
    page_icon="🌍",
    layout="wide",
)

sns.set_theme(style="whitegrid")


def categorizar_esperanza(valor):
    if pd.isna(valor):
        return np.nan
    elif valor < 63.1:
        return "Baja"
    elif valor <= 75.7:
        return "Media"
    else:
        return "Alta"


@st.cache_data
def cargar_datos():
    df = pd.read_csv("data/Life_Expectancy_Data.csv")
    df.columns = df.columns.str.strip()
    df["Life_Expectancy_Category"] = df["Life expectancy"].apply(categorizar_esperanza)
    return df


try:
    df_base = cargar_datos()
except FileNotFoundError:
    st.error(
        "No se encontró el archivo `data/Life_Expectancy_Data.csv`. "
        "Verifica que el CSV esté dentro de la carpeta `data/`."
    )
    st.stop()

# --- BARRA LATERAL: FILTROS EJECUTIVOS ---
st.sidebar.title("Filtros de Exploración")
st.sidebar.caption("Ajusta los criterios para explorar subconjuntos del análisis (2000–2015).")

min_year, max_year = int(df_base["Year"].min()), int(df_base["Year"].max())
rango_anios = st.sidebar.slider(
    "Periodo (años)",
    min_value=min_year,
    max_value=max_year,
    value=(min_year, max_year),
)

status_options = ["Todos"] + sorted(df_base["Status"].dropna().unique().tolist())
status_sel = st.sidebar.selectbox("Estatus de desarrollo", status_options)

cat_options = ["Todas", "Baja", "Media", "Alta"]
cat_sel = st.sidebar.selectbox("Nivel de esperanza de vida", cat_options)

paises_disponibles = sorted(df_base["Country"].dropna().unique().tolist())
paises_sel = st.sidebar.multiselect(
    "Países específicos (opcional, afecta evolución/comparación)",
    options=paises_disponibles,
    default=[],
)

# Aplicar filtros
df_filt = df_base[
    (df_base["Year"] >= rango_anios[0]) & (df_base["Year"] <= rango_anios[1])
].copy()

if status_sel != "Todos":
    df_filt = df_filt[df_filt["Status"] == status_sel]

if cat_sel != "Todas":
    df_filt = df_filt[df_filt["Life_Expectancy_Category"] == cat_sel]

# --- ENCABEZADO Y RESUMEN EJECUTIVO ---
st.title("¿Qué impulsa la esperanza de vida a nivel global?")
st.markdown(
    "Dashboard ejecutivo interactivo basado en el análisis exploratorio (**EDA**) "
    "de **WHO Life Expectancy (2000–2015)** de la Tarea 3. Mantiene los mismos datos, "
    "hallazgos y pruebas estadísticas en un formato claro para audiencias no técnicas."
)

st.info(
    "**Conclusiones clave para la toma de decisiones:**\n"
    "- **Mediana superior a la media:** La mediana global es **72.10 años** frente a una media de **69.22 años** "
    "(sesgo negativo causado por crisis humanitarias, conflictos y epidemias que arrastran el promedio hacia abajo).\n"
    "- **Educación y recursos impulsan la longevidad:** La escolaridad (*Schooling*, $r = 0.75$) y el índice de "
    "recursos e ingresos (*Income composition of resources*, $r = 0.72$) tienen las asociaciones positivas más fuertes.\n"
    "- **Brecha entre niveles de desarrollo:** Los países *Developed* alcanzan una media cercana a **79.2 años**, "
    "frente a **67.1 años** en *Developing* ($p < 0.0001$)."
)

# --- KPIs PRINCIPALES ---
col1, col2, col3, col4 = st.columns(4)

media_actual = df_filt["Life expectancy"].mean()
mediana_actual = df_filt["Life expectancy"].median()

dev_mean = df_base[df_base["Status"] == "Developed"]["Life expectancy"].mean()
devg_mean = df_base[df_base["Status"] == "Developing"]["Life expectancy"].mean()
brecha_global = dev_mean - devg_mean

with col1:
    st.metric(
        "Esperanza de vida media (selección)",
        f"{media_actual:.2f} años" if pd.notna(media_actual) else "N/A",
        delta=f"Mediana: {mediana_actual:.2f} años" if pd.notna(mediana_actual) else None,
        delta_color="off",
    )

with col2:
    st.metric(
        "Brecha Developed vs. Developing",
        f"+{brecha_global:.1f} años",
        delta="79.2 vs 67.1 años (histórico)",
        delta_color="off",
    )

with col3:
    st.metric(
        "Motor positivo principal",
        "Escolaridad (r = 0.75)",
        delta="Ingresos/recursos: r = 0.72",
        delta_color="normal",
    )

with col4:
    st.metric(
        "Riesgo negativo principal",
        "Mortalidad adulta (r = -0.70)",
        delta="VIH/SIDA: r = -0.56",
        delta_color="inverse",
    )

st.divider()

# --- SECCIÓN 1: EVOLUCIÓN, ESTATUS Y CONTRASTE ESTADÍSTICO ---
st.header("1. Evolución Temporal, Brechas de Desarrollo y Casos Críticos")

c_izq, c_der = st.columns(2)

with c_izq:
    st.subheader("Evolución anual promedio (2000–2015)")
    df_evol = df_base[
        (df_base["Year"] >= rango_anios[0]) & (df_base["Year"] <= rango_anios[1])
    ]
    if status_sel != "Todos":
        df_evol = df_evol[df_evol["Status"] == status_sel]

    if paises_sel:
        df_linea = df_evol[df_evol["Country"].isin(paises_sel)]
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.lineplot(
            data=df_linea,
            x="Year",
            y="Life expectancy",
            hue="Country",
            marker="o",
            ax=ax,
        )
        ax.set_title("Evolución de Esperanza de Vida por País Seleccionado", fontweight="bold")
    else:
        tendencia_temp = df_evol.groupby("Year", as_index=False)["Life expectancy"].mean()
        fig, ax = plt.subplots(figsize=(10, 5))
        sns.lineplot(
            data=tendencia_temp,
            x="Year",
            y="Life expectancy",
            marker="o",
            markersize=7,
            color="#1f77b4",
            linewidth=2.5,
            ax=ax,
        )
        ax.set_title(
            "Evolución Temporal del Promedio de Esperanza de Vida Global (2000 - 2015)",
            fontweight="bold",
        )
        ax.grid(True, linestyle="--", alpha=0.6)

    ax.set_xlabel("Año de Registro")
    ax.set_ylabel("Esperanza de Vida Promedio (Años)")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "**Lectura ejecutiva:** Entre 2000 y 2015 la esperanza de vida promedio global crece de ~66.8 a ~71.7 años "
        "(casi 5 años), reflejando mejoras en salud pública, inmunización y condiciones socioeconómicas."
    )

with c_der:
    st.subheader("Distribución por estatus de desarrollo")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax = sns.countplot(
        x="Status",
        data=df_filt,
        palette="Set2",
        hue="Status",
        legend=False,
    )
    ax.set_title("Distribución de Países por Estatus de Desarrollo", fontweight="bold")
    ax.set_xlabel("Estatus de Desarrollo")
    ax.set_ylabel("Frecuencia (Cantidad de Registros)")
    for p in ax.patches:
        h = p.get_height()
        if pd.notna(h) and h > 0:
            ax.annotate(
                f"{int(h)}",
                (p.get_x() + p.get_width() / 2.0, h),
                ha="center",
                va="baseline",
                fontsize=10,
                color="black",
                xytext=(0, 4),
                textcoords="offset points",
            )
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "**Lectura ejecutiva:** El conjunto total reúne 2,426 registros *Developing* frente a 512 *Developed*. "
        "Este desbalance influye en los promedios globales y justifica comparar grupos por separado."
    )

# Prueba estadística de la Parte 1
grupo_dev = df_base[df_base["Status"] == "Developed"]["Life expectancy"].dropna()
grupo_devg = df_base[df_base["Status"] == "Developing"]["Life expectancy"].dropna()
t_stat, p_val = stats.ttest_ind(grupo_dev, grupo_devg, equal_var=False)

with st.container(border=True):
    st.subheader("Prueba de Hipótesis (Parte 1): ¿Existe diferencia real entre Developed y Developing?")
    m1, m2, m3 = st.columns(3)
    m1.metric("Estadístico t (Welch)", f"{t_stat:.4f}")
    m2.metric("Valor p (p-value)", f"{p_val:.4e}")
    m3.metric("Conclusión práctica", "Diferencia significativa")
    st.write(
        "La prueba *t* confirma una diferencia estadísticamente significativa entre países **Developed** "
        "(media ~79.2 años, menor dispersión) y **Developing** (media ~67.1 años, mayor dispersión). "
        "Esto evidencia una brecha estructural de longevidad asociada al nivel de desarrollo y estabilidad."
    )

# Boxplot y Outliers inferiores
st.subheader("Valores Atípicos Inferiores (Límite IQR ≈ 44.20 años)")
fig, ax = plt.subplots(figsize=(10, 3.8))
sns.boxplot(
    x=df_filt["Life expectancy"],
    color="#5dade2",
    flierprops={"markerfacecolor": "red", "marker": "o", "markersize": 6},
    ax=ax,
)
ax.set_title(
    "Distribución de la Esperanza de Vida Global con Identificación de Outliers",
    fontweight="bold",
)
ax.set_xlabel("Esperanza de Vida (Años)")
plt.tight_layout()
st.pyplot(fig)
plt.close(fig)

st.markdown(
    "**Casos críticos por debajo de ~44.2 años (puntos rojos):**\n"
    "- **Sierra Leona (2000–2004, 36.3 a 41.3 años):** Guerra civil y deterioro de salud y agua potable.\n"
    "- **Malawi (2000, 43.1 años) y Zambia (2000–2002, 41.8 a 43.8 años):** Impacto severo de la epidemia de VIH/SIDA.\n"
    "- **Haití (2010, 36.3 años):** Impacto demográfico y sanitario del terremoto de 2010 y crisis asociada."
)

st.divider()

# --- SECCIÓN 2: DETERMINANTES, CATEGORÍAS Y CORRELACIONES ---
st.header("2. Determinantes Clave, Categorías de Longevidad y Correlaciones")

d_izq, d_der = st.columns(2)

with d_izq:
    st.subheader("Escolaridad vs. Esperanza de Vida")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.regplot(
        x="Schooling",
        y="Life expectancy",
        data=df_filt,
        scatter_kws={"alpha": 0.4, "color": "#2e4053", "edgecolor": "w", "s": 30},
        line_kws={"color": "#e74c3c", "linewidth": 2.5},
        ax=ax,
    )
    ax.set_title(
        "Relación y Línea de Tendencia entre Años de Escolaridad y Esperanza de Vida",
        fontweight="bold",
    )
    ax.set_xlabel("Años de Escolaridad (Schooling)")
    ax.set_ylabel("Esperanza de Vida (Años)")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "**Lectura ejecutiva:** La correlación global es de **0.75**. Mayor escolaridad se asocia con "
        "mejores hábitos preventivos en salud, empleo de mayor calidad y bienestar sostenido."
    )

with d_der:
    st.subheader("Visión multidimensional: Escolaridad, Esperanza de Vida, Estatus y PIB")
    df_comb = df_filt[["Schooling", "Life expectancy", "Status", "GDP"]].dropna().copy()
    fig, ax = plt.subplots(figsize=(10, 5.5))
    sns.scatterplot(
        x="Schooling",
        y="Life expectancy",
        hue="Status",
        size="GDP",
        sizes=(20, 400),
        alpha=0.6,
        palette="Set1",
        data=df_comb,
        ax=ax,
    )
    ax.set_title(
        "Análisis Multidimensional: Educación, Riqueza (PIB) y Estatus",
        fontweight="bold",
    )
    ax.set_xlabel("Años de Escolaridad (Schooling)")
    ax.set_ylabel("Esperanza de Vida (Años)")
    ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0, title="Atributos")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.caption(
        "**Lectura ejecutiva:** Los países *Developed* se agrupan arriba a la derecha (mayor escolaridad, "
        "mayor PIB y esperanza de vida alta y estable), mientras los *Developing* presentan mayor dispersión."
    )

v_izq, v_der = st.columns(2)

with v_izq:
    st.subheader("Densidad por categoría (Baja < 63.1 | Media 63.1–75.7 | Alta > 75.7)")
    fig, ax = plt.subplots(figsize=(9, 5))
    orden_categorias = ["Baja", "Media", "Alta"]
    sns.violinplot(
        x="Life_Expectancy_Category",
        y="Life expectancy",
        data=df_filt,
        order=orden_categorias,
        palette="viridis",
        hue="Life_Expectancy_Category",
        legend=False,
        ax=ax,
    )
    ax.set_title(
        "Densidad y Distribución de Esperanza de Vida por Categoría",
        fontweight="bold",
    )
    ax.set_xlabel("Categoría de Esperanza de Vida (Percentiles Parte 2)")
    ax.set_ylabel("Esperanza de Vida Real (Años)")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with v_der:
    st.subheader("Proporción de registros por categoría (Gráfico de torta)")
    conteo_cat = df_filt["Life_Expectancy_Category"].value_counts(dropna=True)
    if not conteo_cat.empty:
        fig, ax = plt.subplots(figsize=(7, 6))
        colores = ["#49a09d", "#5f2c82", "#d68910"]
        ax.pie(
            conteo_cat,
            labels=conteo_cat.index,
            autopct="%1.1f%%",
            startangle=140,
            colors=colores[: len(conteo_cat)],
            textprops={"fontsize": 11, "fontweight": "bold"},
            wedgeprops={"edgecolor": "white", "linewidth": 1.5},
        )
        ax.set_title("Proporción de Registros según Nivel de Esperanza de Vida", fontweight="bold")
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

st.info(
    "**Nota metodológica sobre el gráfico de torta (Parte 3):** En el dataset completo, el nivel **Medio** "
    "concentra **50.2%** de los registros, y **Alto** y **Bajo** ~**24.9%** cada uno. No conviene usar gráficos "
    "de torta cuando hay más de 5 categorías, proporciones muy similares o variables ordinales/temporales."
)

st.subheader("Mapa de calor de correlaciones numéricas")
numeric_cols = df_filt.select_dtypes(include=["float64", "int64"]).columns
if len(numeric_cols) > 1:
    corr_matrix = df_filt[numeric_cols].corr()
    fig, ax = plt.subplots(figsize=(14, 9))
    sns.heatmap(
        corr_matrix,
        annot=True,
        fmt=".2f",
        cmap="coolwarm",
        linewidths=0.5,
        cbar=True,
        ax=ax,
    )
    ax.set_title("Mapa de Calor de Correlaciones - Life Expectancy WHO", fontsize=14, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

st.divider()

# --- SECCIÓN 3: APLICABILIDAD Y LIMITACIONES (PARTE 4) ---
st.header("3. Implicaciones para la Toma de Decisiones y Limitaciones")

c_ap, c_lim = st.columns(2)

with c_ap:
    st.subheader("Aplicabilidad práctica")
    st.markdown(
        "- **Educación y desarrollo como ejes centrales:** La asociación positiva con la escolaridad ($r = 0.75$) "
        "y el índice de recursos e ingresos ($r = 0.72$) muestra que la educación formal y el bienestar "
        "socioeconómico impulsan hábitos preventivos en salud y mejores condiciones de vida.\n"
        "- **Enfoque de largo plazo:** Los resultados respaldan políticas públicas sostenidas en educación, "
        "prevención sanitaria y saneamiento, más allá de intervenciones económicas aisladas.\n"
        "- **Atención a choques extremos:** Desastres naturales, conflictos y epidemias generan caídas "
        "abruptas que exigen respuesta rápida y resguardo de servicios básicos."
    )

with c_lim:
    st.subheader("Limitaciones del estudio")
    st.markdown(
        "- **Valores faltantes en variables clave:** Destacan vacíos en *Population* (~22.06% de nulos) "
        "y *GDP* (~15.25% de nulos), lo que exige cautela al generalizar.\n"
        "- **Factores externos no incluidos:** El dataset (2000–2015) no incorpora variables ambientales "
        "(como contaminación del aire o clima).\n"
        "- **Mejoras futuras:** Sumar variables ambientales y aplicar imputación temporal por país "
        "fortalecería futuros modelos predictivos."
    )

st.divider()

# --- SECCIÓN 4: DETALLE TÉCNICO Y ESCALAMIENTO (EXPANDERS) ---
st.header("4. Detalle Técnico, Dispersión Relativa y Escalamiento")

with st.expander("Ver Coeficiente de Variación (CV) y resumen de variables categóricas"):
    desc_df = df_base.describe().T
    desc_df["CV (%)"] = (desc_df["std"] / desc_df["mean"]) * 100
    st.markdown(
        "El **Coeficiente de Variación (CV)** mide la dispersión relativa frente a la media. "
        "Sobresalen *Population* (~478.17%), *Measles* (~474.31%), *infant deaths* (~389.04%), "
        "*under-five deaths* (~381.59%) y *HIV/AIDS* (~291.13%), mientras *Life expectancy* tiene un CV ~13.7%."
    )
    st.dataframe(
        desc_df[["count", "mean", "std", "min", "50%", "max", "CV (%)"]].sort_values(
            by="CV (%)", ascending=False
        ),
        use_container_width=True,
    )

    cat_cols = df_base.select_dtypes(include=["object"]).columns
    cat_summary = []
    for col in cat_cols:
        vc = df_base[col].value_counts()
        cat_summary.append(
            {
                "Variable": col,
                "No Nulos": int(df_base[col].count()),
                "Valores Únicos": int(df_base[col].nunique()),
                "Moda": vc.index[0] if len(vc) > 0 else None,
                "Frecuencia de la Moda": int(vc.iloc[0]) if len(vc) > 0 else 0,
            }
        )
    st.dataframe(pd.DataFrame(cat_summary), use_container_width=True)

with st.expander("Ver comparativa de escalamiento (MinMaxScaler vs. StandardScaler)"):
    df_mms_ss = df_base[["GDP", "Schooling"]].dropna().copy()
    mms_comp = MinMaxScaler()
    ss_comp = StandardScaler()
    df_mms_ss["GDP_scaled"] = mms_comp.fit_transform(df_mms_ss[["GDP"]])
    df_mms_ss["Schooling_scaled"] = ss_comp.fit_transform(df_mms_ss[["Schooling"]])

    fig, axes = plt.subplots(2, 2, figsize=(14, 9))
    sns.histplot(df_mms_ss["GDP"], kde=True, ax=axes[0, 0], color="#d35400")
    axes[0, 0].set_title("GDP - Distribución Original", fontweight="bold")

    sns.histplot(df_mms_ss["GDP_scaled"], kde=True, ax=axes[0, 1], color="#e67e22")
    axes[0, 1].set_title("GDP - MinMaxScaler [0, 1]", fontweight="bold")

    sns.histplot(df_mms_ss["Schooling"], kde=True, ax=axes[1, 0], color="#27ae60")
    axes[1, 0].set_title("Schooling - Distribución Original", fontweight="bold")

    sns.histplot(df_mms_ss["Schooling_scaled"], kde=True, ax=axes[1, 1], color="#2ecc71")
    axes[1, 1].set_title("Schooling - StandardScaler (Z-Score)", fontweight="bold")

    plt.suptitle(
        "Comparativa de Distribuciones y Escalas: Antes vs. Después del Procesamiento",
        fontsize=14,
        fontweight="bold",
    )
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

    st.markdown(
        "- **Beneficios:** Estabiliza escalas dispares para modelos numéricos.\n"
        "- **Riesgos:** Se pierden unidades directas (dólares o años de estudio) y los datos nulos "
        "sin tratar adecuadamente pueden sesgar el escalamiento."
    )