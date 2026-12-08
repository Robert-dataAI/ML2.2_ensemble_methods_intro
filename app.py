"""
Crear nuestra aplicación: app.py
    Streamlit: estructura y elementos interactivos.
    Plotly Express: gráficos interactivos.
    Pandas: manipulación de datos.
    Seaborn: opcionalmente, para visualizaciones estadísticas.
Te propongo utilizar un menú lateral para navegar entre Titanic y Energy.
"""

import streamlit as st
import pandas as pd
import plotly.express as px

# ==========================================
# 1. CONFIGURATION
# ==========================================

st.set_page_config(page_title="EDA Dashboard", page_icon="📊", layout="wide")

# ==========================================
# 2. DATA IMPORT
# ==========================================


@st.cache_data
def load_titanic():
    return pd.read_csv("data/data_titanic.csv")


@st.cache_data
def load_energy():
    df = pd.read_csv("data/df_nat.csv")
    df["DateTime"] = pd.to_datetime(df["DateTime"])

    return df


df_titanic = load_titanic()
df_energy_nat = load_energy()


# ==========================================
# 3. DATA PREPARATION
# ==========================================

production_columns = [
    "Fioul",
    "Charbon",
    "Gaz",
    "Nucléaire",
    "Eolien",
    "Solaire",
    # "Hydraulique",
    "Bioénergies",
]

df_energy = df_energy_nat.dropna(
    subset=["DateTime", "Consommation"] + production_columns
).copy()

# Production totale
df_energy["Production_totale"] = df_energy[production_columns].sum(axis=1)

# Balance énergétique
df_energy["Balance"] = df_energy["Production_totale"] - df_energy["Consommation"]

# Situation énergétique
df_energy["Situation"] = df_energy["Balance"].apply(
    lambda x: "Excédent" if x > 0 else "Déficit" if x < 0 else "Équilibre"
)

# Date information
df_energy["Year"] = df_energy["DateTime"].dt.year
df_energy["Month"] = df_energy["DateTime"].dt.month


def get_season(month):
    if month in [12, 1, 2]:
        return "Hiver"
    elif month in [3, 4, 5]:
        return "Printemps"
    elif month in [6, 7, 8]:
        return "Été"
    else:
        return "Automne"


df_energy["Saison"] = df_energy["Month"].apply(get_season)


# ==========================================
# 4. SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("📊 EDA Dashboard")

page = st.sidebar.radio("Navigation", ["Accueil", "Titanic", "Energy"])


# ==========================================
# 5. HOME PAGE
# ==========================================

if page == "Accueil":

    st.title("📊 Exploratory Data Analysis Dashboard")

    st.markdown("""
    Bienvenue dans notre application interactive d'analyse exploratoire
    des données.

    Ce projet présente deux datasets :

    🚢 **Titanic Dataset**
    
    Analyse de la distribution des passagers selon leur classe et leur sexe.

    ⚡ **Energy Dataset**

    Analyse de la production électrique, de la consommation,
    des excédents, des déficits et des corrélations entre les sources
    d'énergie.
    """)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Titanic - Nombre de passagers", f"{len(df_titanic):,}")

        st.metric("Titanic - Nombre de variables", df_titanic.shape[1])

    with col2:
        st.metric("Energy - Nombre d'observations", f"{len(df_energy_nat):,}")

        st.metric("Energy - Nombre de variables", df_energy_nat.shape[1])


# ==========================================
# 6. TITANIC DASHBOARD
# ==========================================

elif page == "Titanic":

    st.title("🚢 Titanic Dataset")
    st.markdown("Analyse exploratoire des passagers du Titanic.")

    # Filters
    st.sidebar.subheader("Filtres Titanic")

    selected_sex = st.sidebar.multiselect(
        "Sélectionner le sexe",
        options=df_titanic["Sex"].dropna().unique(),
        default=df_titanic["Sex"].dropna().unique(),
    )

    selected_class = st.sidebar.multiselect(
        "Sélectionner la classe",
        options=sorted(df_titanic["Pclass"].dropna().unique()),
        default=sorted(df_titanic["Pclass"].dropna().unique()),
    )

    df_titanic_filtered = df_titanic[
        (df_titanic["Sex"].isin(selected_sex))
        & (df_titanic["Pclass"].isin(selected_class))
    ]

    # KPIs
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Nombre de passagers", len(df_titanic_filtered))

    with col2:
        st.metric("Nombre d'hommes", (df_titanic_filtered["Sex"] == "male").sum())

    with col3:
        st.metric("Nombre de femmes", (df_titanic_filtered["Sex"] == "female").sum())

    st.divider()

    # Visualization 1: Passengers by class
    st.subheader("1. Répartition des passagers par classe")

    fig_class = px.histogram(
        df_titanic_filtered,
        x="Pclass",
        color="Pclass",
        title="Nombre de passagers par classe",
        labels={"Pclass": "Classe", "count": "Nombre de passagers"},
        category_orders={"Pclass": [1, 2, 3]},
    )

    st.plotly_chart(fig_class, use_container_width=True)

    # Visualization 2: Passengers by sex
    st.subheader("2. Répartition des passagers par sexe")

    fig_sex = px.pie(
        df_titanic_filtered,
        names="Sex",
        title="Proportion des passagers par sexe",
        hole=0.35,
    )

    st.plotly_chart(fig_sex, use_container_width=True)

    # Visualization 3: Class and sex
    st.subheader("3. Répartition par classe et par sexe")

    fig_class_sex = px.histogram(
        df_titanic_filtered,
        x="Pclass",
        color="Sex",
        barmode="group",
        title="Passagers par classe et par sexe",
    )

    st.plotly_chart(fig_class_sex, use_container_width=True)

    # Data table
    with st.expander("Afficher les données Titanic"):
        st.dataframe(df_titanic_filtered, use_container_width=True)

    st.download_button(
        label="📥 Télécharger les données Titanic",
        data=df_titanic_filtered.to_csv(index=False).encode("utf-8"),
        file_name="titanic_data.csv",
        mime="text/csv",
    )


# ==========================================
# 7. ENERGY DASHBOARD
# ==========================================

elif page == "Energy":

    st.title("⚡ Energy Dataset")

    st.markdown("""
    Analyse de la production et de la consommation électrique.
    """)

    # Sidebar filters
    st.sidebar.subheader("Filtres Energy")

    available_years = sorted(df_energy["Year"].unique())

    selected_year = st.sidebar.selectbox("Sélectionner une année", available_years)

    df_year = df_energy[df_energy["Year"] == selected_year].copy()

    # KPIs
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Production moyenne (MW)", f"{df_year['Production_totale'].mean():,.0f}"
        )

    with col2:
        st.metric("Consommation moyenne (MW)", f"{df_year['Consommation'].mean():,.0f}")

    with col3:
        st.metric("Balance moyenne (MW)", f"{df_year['Balance'].mean():,.0f}")

    st.divider()

    # --------------------------------------
    # Visualization 1: Production vs consumption
    # --------------------------------------

    st.subheader("1. Production et consommation électrique")

    df_monthly = (
        df_year.set_index("DateTime")[["Production_totale", "Consommation"]]
        .resample("ME")
        .mean()
        .reset_index()
    )

    fig_energy = px.line(
        df_monthly,
        x="DateTime",
        y=["Production_totale", "Consommation"],
        title="Évolution mensuelle de la production et de la consommation",
        labels={
            "DateTime": "Date",
            "value": "Puissance moyenne (MW)",
            "variable": "Indicateur",
        },
    )

    st.plotly_chart(fig_energy, use_container_width=True)

    # --------------------------------------
    # Visualization 2: Surplus and deficit
    # --------------------------------------

    st.subheader("2. Excédents et déficits de production")

    df_daily = (
        df_year.set_index("DateTime")["Balance"].resample("D").mean().reset_index()
    )

    fig_balance = px.bar(
        df_daily,
        x="DateTime",
        y="Balance",
        color="Balance",
        color_continuous_scale=["red", "green"],
        color_continuous_midpoint=0,
        title="Balance énergétique quotidienne",
    )

    fig_balance.add_hline(y=0, line_dash="dash", line_color="black")

    st.plotly_chart(fig_balance, use_container_width=True)

    # --------------------------------------
    # Visualization 3: Correlation
    # --------------------------------------

    st.subheader("3. Corrélation entre les sources de production")

    correlation_matrix = df_year[production_columns].corr(method="pearson")

    fig_corr = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Matrice de corrélation des sources de production",
    )

    st.plotly_chart(fig_corr, use_container_width=True)

    # --------------------------------------
    # Visualization 4: Seasonal scatter plot
    # --------------------------------------

    st.subheader("4. Production éolienne et solaire selon les saisons")

    selected_season = st.selectbox(
        "Sélectionner une saison", ["Toutes", "Hiver", "Printemps", "Été", "Automne"]
    )

    df_scatter = df_year.copy()

    if selected_season != "Toutes":
        df_scatter = df_scatter[df_scatter["Saison"] == selected_season]

    # Reduce points for better performance
    if len(df_scatter) > 10000:
        df_scatter = df_scatter.sample(n=10000, random_state=42)

    fig_scatter = px.scatter(
        df_scatter,
        x="Eolien",
        y="Solaire",
        color="Saison",
        opacity=0.4,
        title="Corrélation entre production éolienne et solaire",
        labels={
            "Eolien": "Production éolienne (MW)",
            "Solaire": "Production solaire (MW)",
        },
    )

    st.plotly_chart(fig_scatter, use_container_width=True)

    # --------------------------------------
    # Visualization 5: Monthly production
    # --------------------------------------

    st.subheader("5. Évolution mensuelle des sources de production")

    df_sources_monthly = (
        df_year.set_index("DateTime")[production_columns]
        .resample("ME")
        .mean()
        .reset_index()
    )

    fig_sources = px.line(
        df_sources_monthly,
        x="DateTime",
        y=production_columns,
        title="Évolution mensuelle des différentes sources d'énergie",
        labels={
            "DateTime": "Date",
            "value": "Production moyenne (MW)",
            "variable": "Source d'énergie",
        },
    )

    st.plotly_chart(fig_sources, use_container_width=True)

    # --------------------------------------
    # Data table
    # --------------------------------------

    with st.expander("Afficher les données Energy"):
        st.dataframe(df_year, use_container_width=True)

    # ======================================
    # DOWNLOAD ENERGY DATA
    # ======================================

    st.divider()

    st.subheader("Télécharger les données")

    csv_energy = df_year.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Télécharger les données Energy",
        data=csv_energy,
        file_name=f"energy_data_{selected_year}.csv",
        mime="text/csv",
        key="download_energy",
    )
