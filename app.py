import base64
from pathlib import Path
import pandas as pd
import streamlit as st
from pyproj import Transformer
import folium
from folium.plugins import MarkerCluster
from streamlit_folium import st_folium

st.set_page_config(
    page_title="FAUNA DataZone",
    layout="wide",
    initial_sidebar_state="collapsed"
)

def verificar_login():
    if st.session_state.get("autenticado"):
        return True

    st.markdown("""
    <div style="max-width: 400px; margin: 60px auto 10px auto; text-align: center;">
        <h2 style="color: #1b4332; margin-bottom: 0;">FAUNA | DataZone</h2>
        <p style="color: #5c6b63; font-size: 0.9rem;">Acesso restrito &bull; Base Corporativa de Biodiversidade</p>
    </div>
    """, unsafe_allow_html=True)

    _, col_centro, _ = st.columns([1, 1.2, 1])
    with col_centro:
        with st.form("form_login"):
            usuario = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            entrar = st.form_submit_button("Entrar", width="stretch")

            if entrar:
                usuarios_cadastrados = st.secrets.get("usuarios", {})
                if usuario in usuarios_cadastrados and usuarios_cadastrados[usuario]["senha"] == senha:
                    st.session_state["autenticado"] = True
                    st.session_state["usuario_nome"] = usuarios_cadastrados[usuario]["nome"]
                    st.session_state["usuario_perfil"] = usuarios_cadastrados[usuario]["perfil"]
                    st.rerun()
                else:
                    st.error("Usuário ou senha incorretos.")
    return False

if not verificar_login():
    st.stop()




# --- FUNÇÕES AUXILIARES ---
def get_base64_image(image_path: str) -> str:
    path = Path(image_path)
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode()

@st.cache_data
def carregar_dados(caminho_csv: str) -> pd.DataFrame:
    df = pd.read_csv(caminho_csv, sep=";")
    # Converter SIRGAS 2000 / UTM Zona 23S (EPSG:31983) para WGS84 Lat/Lon (EPSG:4326)
    transformer = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)
    lons, lats = transformer.transform(df["utme"].values, df["utmm"].values)
    df["lon"] = lons
    df["lat"] = lats
    return df

# Inicializar estado dos dados na sessão
if "df_fauna" not in st.session_state:
    st.session_state.df_fauna = carregar_dados("ficticios1.csv")

df = st.session_state.df_fauna

# --- CSS CUSTOMIZADO (IDENTIDADE VISUAL FAUNA DATAZONE) ---
img_b64 = get_base64_image("fundo.jpg")
bg_css = f"url('data:image/jpeg;base64,{img_b64}')" if img_b64 else "linear-gradient(135deg, #1b4332, #2d6a4f)"

st.markdown(f"""
<style>
    /* Fundo geral e remoção de margens excessivas */
    .stApp {{
        background-color: #f4f6f4;
    }}
    .block-container {{
        padding-top: 1rem;
        padding-bottom: 2rem;
    }}

    /* Barra superior */
    .top-bar {{
        background-color: #163020;
        color: #d8f3dc;
        text-align: center;
        font-size: 0.75rem;
        letter-spacing: 1.5px;
        padding: 4px 0;
        border-radius: 6px 6px 0 0;
    }}
    .nav-header {{
        background-color: #ffffff;
        padding: 12px 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #e0e5e0;
    }}
    .brand-title {{
        font-size: 1.4rem;
        font-weight: 800;
        color: #1b4332;
    }}
    .brand-sub {{
        font-weight: 300;
        color: #52796f;
    }}

    /* Banner Hero */
    .hero-box {{
        background-image: linear-gradient(to right, rgba(15, 38, 24, 0.82), rgba(15, 38, 24, 0.35)), {bg_css};
        background-size: cover;
        background-position: center;
        padding: 48px 36px;
        border-radius: 0 0 12px 12px;
        color: white;
        margin-bottom: 20px;
    }}
    .hero-box h1 {{
        color: white;
        font-size: 2.3rem;
        font-weight: 700;
        margin-bottom: 6px;
    }}
    .hero-box p {{
        color: #e9ecef;
        font-size: 1.05rem;
        margin-bottom: 0;
    }}

    /* Cartões de KPI */
    .kpi-card {{
        background-color: #ffffff;
        border: 1px solid #e2e8e4;
        border-radius: 10px;
        padding: 18px 22px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
    }}
    .kpi-value {{
        font-size: 1.8rem;
        font-weight: 700;
        color: #1b4332;
        line-height: 1.1;
    }}
    .kpi-label {{
        font-size: 0.9rem;
        color: #5c6b63;
        margin-top: 4px;
    }}

    /* Botões verdes */
    .stButton > button {{
        background-color: #1b4332;
        color: white;
        border-radius: 6px;
        border: none;
        font-weight: 600;
    }}
    .stButton > button:hover {{
        background-color: #2d6a4f;
        color: white;
    }}
</style>
""", unsafe_allow_html=True)

# --- CABEÇALHO E HERO BANNER ---
st.markdown("""
<div class="top-bar">PROTÓTIPO &bull; DADOS FICTÍCIOS</div>
<div class="nav-header">
    <div><span class="brand-title">FAUNA</span> <span class="brand-sub">| DataZone</span></div>
    <div style="color: #2d6a4f; font-size: 0.9rem; font-weight: 600;">
        Base Corporativa de Biodiversidade &bull; SIRGAS 2000 / UTM 23S
    </div>
</div>
<div class="hero-box">
    <h1>Biodiversidade dos nossos projetos</h1>
    <p>Consulte espécies, campanhas e registros em um só lugar.</p>
</div>
""", unsafe_allow_html=True)

# --- BARRA DE PESQUISA RÁPIDA ---
col_search, col_btn_search = st.columns([5, 1])
with col_search:
    termo_busca = st.text_input(
        "Buscar",
        placeholder="Buscar espécie, projeto ou campanha...",
        label_visibility="collapsed"
    )
with col_btn_search:
    st.button("Pesquisar", width="stretch")

# --- LAYOUT PRINCIPAL: FILTROS À ESQUERDA + EXPLORADOR À DIREITA ---
col_filtros, col_principal = st.columns([1, 3.2], gap="large")

with col_filtros:
    st.markdown("### Filtrar registros")

    projetos = ["Todos os projetos"] + sorted(df["projeto"].dropna().unique().tolist())
    sel_projeto = st.selectbox("Projeto", projetos)

    grupos = ["Todos os grupos"] + sorted(df["grupo"].dropna().unique().tolist())
    sel_grupo = st.selectbox("Grupo", grupos)

    campanhas = ["Todas"] + sorted(df["campanha"].dropna().unique().tolist())
    sel_campanha = st.selectbox("Campanha", campanhas)

    metodos = ["Todos"] + sorted(df["metodo"].dropna().unique().tolist())
    sel_metodo = st.selectbox("Método", metodos)

    st.caption("DADOS QUE TRANSFORMAM A CONSERVAÇÃO")

# --- APLICAÇÃO DOS FILTROS ---
df_filtrado = df.copy()

if sel_projeto != "Todos os projetos":
    df_filtrado = df_filtrado[df_filtrado["projeto"] == sel_projeto]
if sel_grupo != "Todos os grupos":
    df_filtrado = df_filtrado[df_filtrado["grupo"] == sel_grupo]
if sel_campanha != "Todas":
    df_filtrado = df_filtrado[df_filtrado["campanha"] == sel_campanha]
if sel_metodo != "Todos":
    df_filtrado = df_filtrado[df_filtrado["metodo"] == sel_metodo]

if termo_busca:
    termo = termo_busca.lower()
    df_filtrado = df_filtrado[
        df_filtrado["especie"].astype(str).str.lower().str.contains(termo) |
        df_filtrado["projeto"].astype(str).str.lower().str.contains(termo) |
        df_filtrado["campanha"].astype(str).str.lower().str.contains(termo)
    ]

# --- INDICADORES (KPIs) NO TOPO DA ÁREA PRINCIPAL ---
with col_principal:
    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{len(df_filtrado)}</div>
            <div class="kpi-label">Registros</div>
        </div>
        """, unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtrado['projeto'].nunique()}</div>
            <div class="kpi-label">Projetos</div>
        </div>
        """, unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="kpi-card">
            <div class="kpi-value">{df_filtrado['grupo'].nunique()}</div>
            <div class="kpi-label">Grupos de fauna</div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # Cabeçalho da seção Explorar + Botões de ação
    head_left, head_mid, head_right = st.columns([2.5, 1, 1])
    with head_left:
        st.markdown("### Explorar registros")
    with head_mid:
        with st.popover("Importar CSV", width="stretch"):
            arquivo_up = st.file_uploader("Selecione um CSV (;)", type=["csv"])
            if arquivo_up is not None:
                novo_df = pd.read_csv(arquivo_up, sep=";")
                transformer = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)
                novo_df["lon"], novo_df["lat"] = transformer.transform(novo_df["utme"].values, novo_df["utmm"].values)
                st.session_state.df_fauna = novo_df
                st.rerun()
    with head_right:
        with st.popover("+ Novo registro", width="stretch"):
            with st.form("form_novo_registro"):
                n_projeto = st.text_input("Projeto", value="testea")
                n_grupo = st.selectbox("Grupo", sorted(df["grupo"].unique().tolist()))
                n_especie = st.text_input("Espécie")
                n_campanha = st.number_input("Campanha", min_value=1, value=1)
                n_metodo = st.text_input("Método", value="busca_ativa")
                n_utme = st.number_input("UTM E (23S)", value=645250)
                n_utmm = st.number_input("UTM N (23S)", value=7784200)
                submitted = st.form_submit_button("Salvar registro")
                if submitted and n_especie:
                    transformer = Transformer.from_crs("EPSG:31983", "EPSG:4326", always_xy=True)
                    n_lon, n_lat = transformer.transform(n_utme, n_utmm)
                    nova_linha = pd.DataFrame([{
                        "id": len(df) + 1,
                        "projeto": n_projeto,
                        "campanha": n_campanha,
                        "metodo": n_metodo,
                        "grupo": n_grupo,
                        "especie": n_especie,
                        "zona": "23K",
                        "utme": n_utme,
                        "utmm": n_utmm,
                        "lon": n_lon,
                        "lat": n_lat
                    }])
                    st.session_state.df_fauna = pd.concat([df, nova_linha], ignore_index=True)
                    st.success("Registro adicionado!")
                    st.rerun()

    # Abas Mapa e Tabela
    aba_mapa, aba_tabela = st.tabs(["Mapa", "Tabela"])

    with aba_mapa:
        if not df_filtrado.empty:
            centro_lat = df_filtrado["lat"].mean()
            centro_lon = df_filtrado["lon"].mean()
            mapa = folium.Map(
                location=[centro_lat, centro_lon],
                zoom_start=11,
                tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
                attr="Esri World Imagery"
            )
            cluster = MarkerCluster().add_to(mapa)

            for _, row in df_filtrado.iterrows():
                popup_html = f"""
                <div style="font-family: sans-serif; font-size: 12px; min-width: 170px;">
                    <b>Registro #{row.get('id', '-')}</b><br>
                    <b>Espécie:</b> {row['especie']}<br>
                    <b>Projeto:</b> {row['projeto']}<br>
                    <b>Método:</b> {row['metodo']}<br>
                    <b>UTM E:</b> {row['utme']}<br>
                    <b>UTM N:</b> {row['utmm']}<br>
                    <span style="color: #666; font-size: 10px;">SIRGAS 2000 / UTM {row.get('zona', '23S')}</span>
                </div>
                """
                folium.CircleMarker(
                    location=[row["lat"], row["lon"]],
                    radius=7,
                    color="#ffffff",
                    weight=2,
                    fill=True,
                    fill_color="#1b4332",
                    fill_opacity=0.9,
                    popup=folium.Popup(popup_html, max_width=250)
                ).add_to(cluster)

            st_folium(mapa, width="stretch", height=360)
        else:
            st.warning("Nenhum registro encontrado para os filtros selecionados.")

        # Tabela resumida abaixo do mapa (como no mockup)
        colunas_resumo = ["especie", "projeto", "grupo", "campanha", "metodo"]
        st.dataframe(
            df_filtrado[colunas_resumo].rename(columns={
                "especie": "Espécie",
                "projeto": "Projeto",
                "grupo": "Grupo",
                "campanha": "Campanha",
                "metodo": "Método"
            }),
            width="stretch",
            height=200,
            hide_index=True
        )

    with aba_tabela:
        st.dataframe(df_filtrado.drop(columns=["lat", "lon"], errors="ignore"), width="stretch", height=520)