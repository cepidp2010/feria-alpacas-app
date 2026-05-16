import streamlit as st
import pandas as pd
import plotly.express as px
from PIL import Image
import scipy.stats as stats # Librería para el cálculo de Spearman

st.set_page_config(page_title="Feria de Alpacas - Resultados", layout="wide")

# --- LOGO ---
try:
    imagen_logo = Image.open("Logo_alpacas.png")
    col_l1, col_l2, col_l3 = st.columns([1, 1, 1])
    with col_l2:
        st.image(imagen_logo, use_container_width=True)
except:
    st.markdown("<h1 style='text-align: center;'>🦙 Portal de Resultados Feria de Alpacas</h1>", unsafe_allow_html=True)

sheet_id = "1oyYN8-m1R8pNaT9ycGY30e2bQVtiiyiuxOPGahHuPvA"
url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"

@st.cache_data(ttl=5)
def load_data():
    try:
        data = pd.read_csv(url)
        data.columns = data.columns.str.strip()
        cols_tecnicas = ["Finura (um)", "DED (um)", "CVD (%)", "FC (%)", "IC (°/mm)"]
        for col in cols_tecnicas:
            if col in data.columns:
                data[col] = pd.to_numeric(data[col].astype(str).str.replace(',', '.'), errors='coerce')
        mapa_puntos = {"Primer Lugar": 5, "Segundo Lugar": 4, "Tercer Lugar": 3}
        data['Puntaje'] = data['Puesto'].map(mapa_puntos).fillna(0)
        return data
    except Exception as e:
        st.error(f"Error de conexión: {e}")
        return pd.DataFrame()

df = load_data()

if not df.empty:
    # --- ESTRUCTURA DE PESTAÑAS EXTENDIDA ---
    tab_juzgamiento, tab_tendencias, tab_correlaciones, tab_ranking = st.tabs([
        "🔍 Resultados por Categoría", 
        "📈 Análisis de fibra", 
        "🔬 Correlaciones fenotípicas",
        "📊 Ranking General"
    ])

    # 1. PESTAÑA JUZGAMIENTO (CON GRÁFICOS DE BARRAS REINTEGRADOS)
    with tab_juzgamiento:
        st.sidebar.header("Filtros de la Serie")
        raza_sel = st.sidebar.selectbox("Raza:", df["Raza"].unique())
        df_f1 = df[df["Raza"] == raza_sel]
        sexo_sel = st.sidebar.selectbox("Sexo:", df_f1["Sexo"].unique())
        df_f2 = df_f1[df_f1["Sexo"] == sexo_sel]
        color_sel = st.sidebar.selectbox("Color:", df_f2["Color"].unique())
        df_f3 = df_f2[df_f2["Color"] == color_sel]
        cat_sel = st.sidebar.selectbox("Categoría:", df_f3["Categoría"].unique())
        df_final = df_f3[df_f3["Categoría"] == cat_sel].sort_values(by="Puesto")

        st.subheader(f"📍 Categoría: {raza_sel} {sexo_sel} {color_sel} - Cat. {cat_sel}")
        
        # Muestra de Campeones si existen en la serie actual
        col_camp = "Campeon de la raza"
        if col_camp in df_final.columns:
            ganadores = df_final[df_final[col_camp].fillna("").str.contains("Campeón|Reservado", case=False, na=False)]
            for _, g in ganadores.iterrows():
                st.success(f"🏅 **{g[col_camp]}**: Brete {g['Brete']} - {g['Propietario']}")

        # Tabla de Posiciones Principal
        st.dataframe(df_final.drop(columns=['Puntaje'], errors='ignore'), use_container_width=True, hide_index=True)

        # REINTEGRACIÓN: Gráficos Comparativos por Brete debajo de la tabla
        if not df_final.empty:
            st.divider()
            st.subheader("📉 Análisis de Fibra por brete")
            col_g1, col_g2 = st.columns(2)

            with col_g1:
                st.write("**Diámetro, Desviación Estándar y Coeficiente de Variación**")
                # Gráfico de Barras Verticales Agrupadas
                fig_bar_vert = px.bar(
                    df_final, 
                    x="Brete", 
                    y=["Finura (um)", "DED (um)", "CVD (%)"],
                    barmode="group",
                    title="Comparativa: Finura, DED y CVD por Brete",
                    labels={"value": "Escala de Medida", "variable": "Parámetro Técnica", "Brete": "N° Brete"}
                )
                fig_bar_vert.update_xaxes(type='category')
                st.plotly_chart(fig_bar_vert, use_container_width=True)

            with col_g2:
                st.write("**Índice de Curvatura y Factor de Confort**")
                # Gráfico de Barras Horizontales Agrupadas
                fig_bar_horiz = px.bar(
                    df_final, 
                    y="Brete", 
                    x=["FC (%)", "IC (°/mm)"],
                    barmode="group",
                    orientation="h",
                    title="Comparativa: Confort e Índice de Curvatura por Brete",
                    labels={"value": "Escala de Medida", "variable": "Parámetro de Calidad", "Brete": "N° Brete"},
                    color_discrete_sequence=px.colors.qualitative.Pastel
                )
                fig_bar_horiz.update_yaxes(type='category')
                st.plotly_chart(fig_bar_horiz, use_container_width=True)

    # 2. PESTAÑA TENDENCIAS
    with tab_tendencias:
        st.header("📈 Análisis de Fibra")
        df_tendencia = df.groupby(["Raza", "Categoría"])[["Finura (um)", "DED (um)", "CVD (%)", "FC (%)", "IC (°/mm)"]].mean().reset_index()
        orden_cat = {"A": 1, "B": 2, "C": 3, "D": 4}
        df_tendencia["orden"] = df_tendencia["Categoría"].map(orden_cat)
        df_tendencia = df_tendencia.sort_values(["Raza", "orden"])

        col_t1, col_t2 = st.columns(2)
        with col_t1:
            st.plotly_chart(px.line(df_tendencia, x="Categoría", y="Finura (um)", color="Raza", markers=True, title="Tendencia de Finura (Media)"), use_container_width=True)
            st.plotly_chart(px.line(df_tendencia, x="Categoría", y="CVD (%)", color="Raza", markers=True, title="Tendencia de Uniformidad (CVD %)"), use_container_width=True)
        with col_t2:
            st.plotly_chart(px.line(df_tendencia, x="Categoría", y="FC (%)", color="Raza", markers=True, title="Tendencia de Factor de Confort"), use_container_width=True)
            st.plotly_chart(px.line(df_tendencia, x="Categoría", y="IC (°/mm)", color="Raza", markers=True, title="Tendencia de Índice de Curvatura"), use_container_width=True)

    # 3. PESTAÑA CORRELACIONES
    with tab_correlaciones:
        st.header("🔬 Correlaciones Fenotípicas")
        st.write("Evalúa las relaciones biológicas y de fibra de los animales evaluados.")

        raza_corr = st.radio("Filtrar análisis por Raza:", ["Todas", "Huacaya", "Suri"], horizontal=True)
        df_corr = df if raza_corr == "Todas" else df[df["Raza"] == raza_corr]
        df_corr_clean = df_corr.dropna(subset=["Finura (um)", "FC (%)", "IC (°/mm)"])

        if len(df_corr_clean) > 2:
            col_c1, col_c2 = st.columns(2)

            with col_c1:
                rho_fc, p_fc = stats.spearmanr(df_corr_clean["Finura (um)"], df_corr_clean["FC (%)"])
                fig_scat1 = px.scatter(
                    df_corr_clean, x="Finura (um)", y="FC (%)", 
                    color="Raza", hover_data=["Brete", "Propietario"],
                    trendline="ols",
                    title=f"Diámetro de Fibra vs Factor de Confort<br><sup>Spearman rho: {rho_fc:.3f} (p-val: {p_fc:.4f})</sup>",
                    labels={"Finura (um)": "Diámetro de Fibra (µm)", "FC (%)": "Factor de Confort (%)"}
                )
                st.plotly_chart(fig_scat1, use_container_width=True)

            with col_c2:
                rho_ic, p_ic = stats.spearmanr(df_corr_clean["Finura (um)"], df_corr_clean["IC (°/mm)"])
                fig_scat2 = px.scatter(
                    df_corr_clean, x="Finura (um)", y="IC (°/mm)", 
                    color="Raza", hover_data=["Brete", "Propietario"],
                    trendline="ols",
                    title=f"Diámetro de Fibra vs Índice de Curvatura<br><sup>Spearman rho: {rho_ic:.3f} (p-val: {p_ic:.4f})</sup>",
                    labels={"Finura (um)": "Diámetro de Fibra (µm)", "IC (°/mm)": "Índice de Curvatura (°/mm)"}
                )
                st.plotly_chart(fig_scat2, use_container_width=True)
        else:
            st.info("Se necesitan al menos 3 registros con datos de Finura, Confort y Curvatura para calcular las correlaciones.")

    # 4. PESTAÑA RANKING
    with tab_ranking:
        st.header("🏁 Ranking General")
        ranking_gen = df.groupby("Propietario")["Puntaje"].sum().reset_index()
        ranking_gen = ranking_gen[ranking_gen["Puntaje"] > 0].sort_values(by="Puntaje", ascending=False)
        if not ranking_gen.empty:
            fig_global = px.bar(ranking_gen, x="Propietario", y="Puntaje", text="Puntaje", color="Puntaje", color_continuous_scale="Reds")
            st.plotly_chart(fig_global, use_container_width=True)
            st.table(ranking_gen.assign(Posición=range(1, len(ranking_gen) + 1)).set_index('Posición'))

else:
    st.warning("Cargando datos...")