import streamlit as st, sqlite3, pandas as pd, joblib, bcrypt, os
import plotly.graph_objects as go
import plotly.express as px

DB_PATH = 'clinica.db'
MODEL_PATH = 'modelo_clinico.pkl'
NGROK_TOKEN = '3DHVoEFV4FzcptM01ZNVoXwAkKc_4FgEroEQeGEdMbHtdsXy6'

st.set_page_config(page_title='Clinica - Plataforma de Saude', page_icon='hospital', layout='wide', initial_sidebar_state='expanded')



st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}

/* ── Fundo e cor base ── */
.stApp{background:#eef4f2 !important;color:#1a2e2a !important;}
.main .block-container{padding-top:2rem;}

/* ── Forcar tema claro em TODOS os inputs ── */
input, textarea, select,
.stTextInput input,
.stNumberInput input,
.stSelectbox div[data-baseweb="select"] > div,
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input {
    background-color: #ffffff !important;
    color: #1a2e2a !important;
    border: 1.5px solid #b2dfdb !important;
    border-radius: 10px !important;
    font-size: 0.95rem !important;
}
input:focus, .stTextInput input:focus, .stNumberInput input:focus {
    border-color: #00897b !important;
    box-shadow: 0 0 0 3px rgba(0,137,123,0.15) !important;
    outline: none !important;
}
/* Labels */
label, .stTextInput label, .stNumberInput label,
.stSelectbox label, [data-testid="stWidgetLabel"] p {
    color: #37474f !important;
    font-size: 0.88rem !important;
    font-weight: 600 !important;
}
/* Selectbox dropdown */
[data-baseweb="select"] * { color: #1a2e2a !important; background: #fff !important; }
[data-baseweb="popover"] * { background: #fff !important; color: #1a2e2a !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"]{background:linear-gradient(180deg,#004d40 0%,#00695c 55%,#00897b 100%) !important;}
[data-testid="stSidebar"] *{color:#e0f2f1 !important;}
[data-testid="stSidebar"] .stButton>button{
    background:rgba(255,255,255,0.07);
    border:1px solid rgba(255,255,255,0.15);
    color:#e0f2f1 !important;
    border-radius:12px;padding:12px 16px;
    font-weight:500;transition:all 0.25s;
    width:100%;text-align:left;font-size:0.92rem;
    margin-bottom:2px;
}
[data-testid="stSidebar"] .stButton>button:hover{
    background:rgba(255,255,255,0.18);
    transform:translateX(5px);
    border-color:rgba(255,255,255,0.35);
}

/* ── Botoes ── */
.stButton>button{
    border-radius:10px !important;
    font-weight:600 !important;
    transition:all 0.2s !important;
    border: 1.5px solid #b2dfdb !important;
    color: #00695c !important;
    background: #fff !important;
}
.stButton>button:hover{ border-color:#00897b !important; background:#e0f2f1 !important; }
.stButton>button[kind="primary"]{
    background:linear-gradient(135deg,#00897b,#00695c) !important;
    color:#fff !important;border:none !important;
    border-radius:12px !important;font-weight:600 !important;
    box-shadow:0 4px 15px rgba(0,137,123,0.35) !important;
}
.stButton>button[kind="primary"]:hover{
    transform:translateY(-2px) !important;
    box-shadow:0 6px 22px rgba(0,137,123,0.5) !important;
}
/* ── Sidebar buttons — override global white bg ── */
[data-testid="stSidebar"] .stButton>button{
    background: rgba(255,255,255,0.08) !important;
    border: 1px solid rgba(255,255,255,0.2) !important;
    color: #e0f2f1 !important;
    border-radius:12px !important;
    padding:12px 16px !important;
    font-weight:500 !important;
    width:100% !important;
    text-align:left !important;
    font-size:0.92rem !important;
    margin-bottom:3px !important;
}
[data-testid="stSidebar"] .stButton>button:hover{
    background: rgba(255,255,255,0.22) !important;
    border-color: rgba(255,255,255,0.4) !important;
    transform: translateX(5px) !important;
    color: #ffffff !important;
}
[data-testid="stSidebar"] .stButton>button p{
    color: #e0f2f1 !important;
}

/* ── Cards ── */
.card{
    background:#fff;border-radius:16px;padding:24px 28px;
    box-shadow:0 2px 14px rgba(0,0,0,0.07);margin-bottom:20px;
    border-left:5px solid #00897b;
    transition:box-shadow 0.2s,transform 0.2s;
}
.card:hover{box-shadow:0 6px 24px rgba(0,0,0,0.13);transform:translateY(-2px);}
.card-danger{border-left-color:#e53935;}
.card-warning{border-left-color:#fb8c00;}
.card-success{border-left-color:#43a047;}

/* ── Titulos ── */
.page-title{font-size:1.8rem;font-weight:700;color:#004d40;margin-bottom:4px;}
.page-subtitle{font-size:0.95rem;color:#607d8b;margin-bottom:24px;}
h1,h2,h3,h4{color:#004d40 !important;}
p{color:#37474f;}

/* ── Badges ── */
.badge{display:inline-block;padding:8px 24px;border-radius:50px;font-weight:700;font-size:1.15rem;letter-spacing:0.5px;}
.badge-alto{background:#fde8e8;color:#c62828;border:2px solid #c62828;}
.badge-medio{background:#fff8e1;color:#e65100;border:2px solid #fb8c00;}
.badge-baixo{background:#e8f5e9;color:#2e7d32;border:2px solid #43a047;}

/* ── Stat boxes ── */
.stat-box{background:#fff;border-radius:14px;padding:22px 16px;text-align:center;box-shadow:0 2px 10px rgba(0,0,0,0.07);border-top:4px solid #00897b;transition:all 0.2s;}
.stat-box:hover{transform:translateY(-3px);box-shadow:0 6px 20px rgba(0,0,0,0.12);}
.stat-number{font-size:2.4rem;font-weight:700;color:#00695c;}
.stat-label{font-size:0.75rem;color:#90a4ae;font-weight:600;text-transform:uppercase;letter-spacing:1.2px;margin-top:4px;}

/* ── Barras de probabilidade ── */
.prob-bar-wrap{margin:10px 0;}
.prob-bar-label{font-size:0.88rem;color:#37474f;margin-bottom:5px;font-weight:600;}
.prob-bar-bg{background:#e8f5e9;border-radius:50px;height:16px;overflow:hidden;box-shadow:inset 0 1px 3px rgba(0,0,0,0.08);}
.prob-bar-fill{height:16px;border-radius:50px;transition:width 1s ease;}

/* ── Login ── */
.login-wrap{background:#fff;border-radius:20px;padding:40px 36px;box-shadow:0 8px 40px rgba(0,0,0,0.12);}
.login-title{text-align:center;font-size:1.6rem;font-weight:700;color:#004d40;margin-bottom:4px;}
.login-sub{text-align:center;font-size:0.85rem;color:#90a4ae;margin-bottom:28px;}

/* ── Tabela ── */
[data-testid="stDataFrame"]{border-radius:12px;overflow:hidden;box-shadow:0 2px 10px rgba(0,0,0,0.07);}
[data-testid="stDataFrame"] *{color:#1a2e2a !important;background:#fff !important;}
thead tr th{background:#e0f2f1 !important;color:#004d40 !important;font-weight:700 !important;}
tbody tr:hover td{background:#f1f8f6 !important;}

/* ── Metrics ── */
[data-testid="stMetric"]{background:#fff;border-radius:12px;padding:16px;box-shadow:0 2px 8px rgba(0,0,0,0.06);}
[data-testid="stMetricValue"]{color:#00695c !important;}
[data-testid="stMetricLabel"]{color:#607d8b !important;}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]{background:#e0f2f1;border-radius:10px;padding:4px;}
.stTabs [data-baseweb="tab"]{border-radius:8px;color:#37474f !important;font-weight:500;}
.stTabs [aria-selected="true"]{background:#fff !important;color:#004d40 !important;font-weight:700 !important;}

/* ── Alerts ── */
.stAlert{border-radius:12px !important;}
[data-testid="stAlert"] *{color:#1a2e2a !important;}

/* ── Divider ── */
hr{border-color:#b2dfdb !important;}

/* ── Tooltips e badges inline ── */
.tooltip-info{font-size:0.75rem;color:#80cbc4;margin-top:2px;font-style:italic;}
.alerta-item{display:inline-block;background:#fde8e8;color:#c62828;border-radius:8px;padding:4px 12px;font-size:0.82rem;font-weight:600;margin:3px;border:1px solid #ef9a9a;}
.normal-item{display:inline-block;background:#e8f5e9;color:#2e7d32;border-radius:8px;padding:4px 12px;font-size:0.82rem;font-weight:600;margin:3px;border:1px solid #a5d6a7;}

/* ── Animacao pulse ── */
@keyframes pulse{0%{opacity:1;}50%{opacity:0.35;}100%{opacity:1;}}
.pulse{animation:pulse 1.4s infinite;}

/* ── Toast notification ── */
.toast{
    position:fixed;bottom:30px;right:30px;z-index:9999;
    background:#00897b;color:#fff;
    padding:16px 24px;border-radius:16px;
    box-shadow:0 8px 28px rgba(0,137,123,0.5);
    font-weight:600;font-size:0.95rem;
    display:flex;align-items:center;gap:12px;
    animation:slideUp 0.4s ease;
    min-width:280px;max-width:360px;
}
.toast-icon{font-size:1.4rem;}
.toast-title{font-size:0.78rem;opacity:0.85;font-weight:400;margin-bottom:2px;}
.toast-msg{font-size:0.95rem;font-weight:700;}
@keyframes slideUp{from{transform:translateY(50px);opacity:0;}to{transform:translateY(0);opacity:1;}}
/* ── Scrollbar ── */
::-webkit-scrollbar{width:6px;height:6px;}
::-webkit-scrollbar-track{background:#eef4f2;}
::-webkit-scrollbar-thumb{background:#80cbc4;border-radius:3px;}

/* ── Esconder menu hamburguer e footer do Streamlit ── */
#MainMenu {visibility: hidden !important;}
footer {visibility: hidden !important;}
[data-testid="stToolbar"] {display: none !important;}
[data-testid="stDecoration"] {display: none !important;}
header[data-testid="stHeader"] {background: transparent !important; height: 0 !important;}



/* ── Modo escuro ── */
.dark-mode .stApp { background: #0f1923 !important; color: #e0f2f1 !important; }
.dark-mode .card { background: #1a2634 !important; color: #e0f2f1 !important; }
.dark-mode .stat-box { background: #1a2634 !important; }
.dark-mode .page-title { color: #80cbc4 !important; }
.dark-mode .page-subtitle { color: #80cbc4 !important; }
.dark-mode input, .dark-mode textarea {
    background: #1a2634 !important;
    color: #e0f2f1 !important;
    border-color: #00695c !important;
}
</style>""", unsafe_allow_html=True)

# ── DB helpers ──
def get_conn(): return sqlite3.connect('clinica.db', check_same_thread=False)

def verificar_login(u,p):
    conn=get_conn(); cur=conn.cursor(); cur.execute("SELECT password FROM usuarios WHERE user=?",(u,)); row=cur.fetchone(); conn.close()
    return False if row is None else bcrypt.checkpw(p.encode(),row[0].encode())

def cadastrar_usuario(u,p):
    try:
        h=bcrypt.hashpw(p.encode(),bcrypt.gensalt()).decode(); conn=get_conn()
        conn.execute("INSERT INTO usuarios(user,password)VALUES(?,?)",(u,h)); conn.commit(); conn.close(); return True
    except sqlite3.IntegrityError: return False

def listar_pacientes():
    conn=get_conn(); df=pd.read_sql("SELECT id,nome,idade FROM pacientes ORDER BY nome",conn); conn.close(); return df

def buscar_pacientes(q):
    conn=get_conn(); df=pd.read_sql("SELECT id,nome,idade FROM pacientes WHERE lower(nome) LIKE ? ORDER BY nome",conn,params=(f'%{q.lower()}%',)); conn.close(); return df

def cadastrar_paciente(n,i):
    conn=get_conn(); conn.execute("INSERT INTO pacientes(nome,idade)VALUES(?,?)",(n,i)); conn.commit(); conn.close()

def listar_todos_exames(filtro_pac="", filtro_res=""):
    conn = get_conn()
    q = """SELECT e.id, p.nome, e.data_exame, e.glicose, e.pressao, e.imc, e.colesterol, e.resultado_ia
           FROM exames e JOIN pacientes p ON p.id = e.id_paciente
           WHERE lower(p.nome) LIKE ? """
    params = [f"%{filtro_pac.lower()}%"]
    if filtro_res and filtro_res != "Todos":
        q += " AND e.resultado_ia = ?"
        params.append(filtro_res)
    q += " ORDER BY e.data_exame DESC"
    df = pd.read_sql(q, conn, params=params)
    conn.close()
    return df

def atualizar_exame(eid, g, p, i, c, res):
    conn = get_conn()
    conn.execute("UPDATE exames SET glicose=?,pressao=?,imc=?,colesterol=?,resultado_ia=? WHERE id=?",
                 (g, p, i, c, res, eid))
    conn.commit(); conn.close()

def deletar_exame(eid):
    conn = get_conn()
    conn.execute("DELETE FROM exames WHERE id=?", (eid,))
    conn.commit(); conn.close()

def listar_todos_exames(filtro_pac="", filtro_res=""):
    conn = get_conn()
    q = """SELECT e.id, p.nome, e.data_exame, e.glicose, e.pressao, e.imc, e.colesterol, e.resultado_ia
           FROM exames e JOIN pacientes p ON p.id = e.id_paciente
           WHERE lower(p.nome) LIKE ? """
    params = [f"%{filtro_pac.lower()}%"]
    if filtro_res and filtro_res != "Todos":
        q += " AND e.resultado_ia = ?"
        params.append(filtro_res)
    q += " ORDER BY e.data_exame DESC"
    df = pd.read_sql(q, conn, params=params)
    conn.close()
    return df

def atualizar_exame(eid, g, p, i, c, res):
    conn = get_conn()
    conn.execute("UPDATE exames SET glicose=?,pressao=?,imc=?,colesterol=?,resultado_ia=? WHERE id=?",
                 (g, p, i, c, res, eid))
    conn.commit(); conn.close()

def deletar_exame(eid):
    conn = get_conn()
    conn.execute("DELETE FROM exames WHERE id=?", (eid,))
    conn.commit(); conn.close()

def listar_config_exames():
    conn=get_conn(); df=pd.read_sql("SELECT * FROM config_exames ORDER BY tipo_exame",conn); conn.close(); return df

def atualizar_limite(t,l):
    conn=get_conn(); conn.execute("UPDATE config_exames SET limite_alerta=? WHERE tipo_exame=?",(l,t)); conn.commit(); conn.close()

def salvar_exame(ip,g,p,i,c,r):
    conn=get_conn(); conn.execute("INSERT INTO exames(id_paciente,glicose,pressao,imc,colesterol,resultado_ia)VALUES(?,?,?,?,?,?)",(ip,g,p,i,c,r)); conn.commit(); conn.close()

def historico_exames(ip):
    conn=get_conn()
    df=pd.read_sql("SELECT data_exame AS Data,glicose AS Glicose,pressao AS Pressao,imc AS IMC,colesterol AS Colesterol,resultado_ia AS Resultado FROM exames WHERE id_paciente=? ORDER BY data_exame DESC",conn,params=(ip,))
    conn.close(); return df

def contar_stats():
    conn=get_conn(); cur=conn.cursor()
    cur.execute("SELECT COUNT(*) FROM pacientes"); p=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM exames"); e=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM exames WHERE resultado_ia='ALTO RISCO'"); a=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM exames WHERE resultado_ia='MEDIO RISCO'"); m=cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM exames WHERE resultado_ia='BAIXO RISCO'"); b=cur.fetchone()[0]
    conn.close(); return p,e,a,m,b

def historico_geral():
    conn=get_conn()
    df=pd.read_sql("SELECT p.nome,e.data_exame,e.resultado_ia FROM exames e JOIN pacientes p ON p.id=e.id_paciente ORDER BY e.data_exame DESC LIMIT 50",conn)
    conn.close(); return df

@st.cache_resource
def carregar_modelo():
    if os.path.exists('modelo_clinico.pkl'): return joblib.load('modelo_clinico.pkl')
    return None

def predizer_risco(modelo,idade,g,p,i,c):
    entrada=pd.DataFrame([{"idade":idade,"glicose":g,"pressao":p,"imc":i,"colesterol":c}])
    classe=modelo.predict(entrada)[0]; probs=modelo.predict_proba(entrada)[0]
    mapa={0:"BAIXO RISCO",1:"MEDIO RISCO",2:"ALTO RISCO"}
    return mapa[int(classe)],{"Baixo Risco":round(float(probs[0])*100,1),"Medio Risco":round(float(probs[1])*100,1),"Alto Risco":round(float(probs[2])*100,1)}

LIMITES_NORMAIS={"Glicose":(70,99,"mg/dL"),"Pressao":(90,120,"mmHg"),"IMC":(18.5,24.9,"kg/m2"),"Colesterol":(0,199,"mg/dL")}

def checar_alertas(g,p,i,c,limites_db):
    alertas=[]; normais=[]
    vals={"Glicose":g,"Pressao":p,"IMC":i,"Colesterol":c}
    for _,row in limites_db.iterrows():
        t=row["tipo_exame"]; v=vals.get(t,0); l=row["limite_alerta"]; u=row["unidade"]
        if v>=l: alertas.append(f"{t}: {v} {u} (limite {l})")
        else: normais.append(f"{t}: {v} {u}")
    return alertas,normais

if "logado" not in st.session_state:
    st.session_state.logado=False; st.session_state.usuario=""; st.session_state.pagina="login"

import os as _os

STREAMLIT_CONFIG_DIR = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), ".streamlit")
STREAMLIT_CONFIG_FILE = _os.path.join(STREAMLIT_CONFIG_DIR, "config.toml")

THEME_LIGHT = """[theme]
base = "light"
primaryColor = "#00897b"
backgroundColor = "#eef4f2"
secondaryBackgroundColor = "#ffffff"
textColor = "#1a2e2a"
"""

THEME_DARK = """[theme]
base = "dark"
primaryColor = "#00a884"
backgroundColor = "#111b21"
secondaryBackgroundColor = "#202c33"
textColor = "#e9edef"
"""

def apply_theme(dark: bool):
    _os.makedirs(STREAMLIT_CONFIG_DIR, exist_ok=True)
    with open(STREAMLIT_CONFIG_FILE, "w") as f:
        f.write(THEME_DARK if dark else THEME_LIGHT)

def render_topbar():
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

    # Injetar CSS dark mode ANTES de qualquer render
    if st.session_state.dark_mode:
        st.markdown("""<style>
        /* Fundo principal */
        .stApp { background-color: #111b21 !important; }
        .main .block-container { background-color: #111b21 !important; }
        [data-testid="stAppViewContainer"] { background-color: #111b21 !important; }

        /* Textos principais — so elementos de texto, nao divs genericas */
        .stApp p { color: #e9edef !important; }
        .stApp h1, .stApp h2, .stApp h3, .stApp h4 { color: #e9edef !important; }
        .stApp label { color: #8696a0 !important; }
        [data-testid="stWidgetLabel"] p { color: #8696a0 !important; }
        .stApp .stMarkdown p { color: #aebac1 !important; }
        .page-title { color: #e9edef !important; }
        .page-subtitle { color: #8696a0 !important; }
        .stat-label { color: #8696a0 !important; }
        .stat-number { color: #00a884 !important; }

        /* Cards */
        .card { background: #202c33 !important; border-left-color: #00a884 !important; }
        .card-danger  { border-left-color: #f15c6d !important; }
        .card-warning { border-left-color: #ffa940 !important; }
        .card-success { border-left-color: #00a884 !important; }
        .stat-box { background: #202c33 !important; border-top-color: #00a884 !important; }

        /* Inputs */
        input, textarea {
            background-color: #2a3942 !important;
            color: #e9edef !important;
            border-color: #3b4a54 !important;
        }
        div[data-baseweb="select"] > div {
            background-color: #2a3942 !important;
            color: #e9edef !important;
            border-color: #3b4a54 !important;
        }
        ul[data-baseweb="menu"] { background-color: #233138 !important; }
        li[role="option"] { color: #e9edef !important; }
        li[role="option"]:hover { background-color: #3b4a54 !important; }

        /* Tabs */
        div[data-baseweb="tab-list"] { background-color: #202c33 !important; }
        button[data-baseweb="tab"] { color: #8696a0 !important; }
        button[aria-selected="true"] { background-color: #2a3942 !important; color: #00a884 !important; }

        /* Botoes */
        .stButton > button {
            background-color: #202c33 !important;
            color: #e9edef !important;
            border-color: #3b4a54 !important;
        }
        .stButton > button:hover {
            background-color: #2a3942 !important;
            border-color: #00a884 !important;
            color: #00a884 !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg,#00a884,#008069) !important;
            color: #fff !important;
            border: none !important;
        }

        /* Metricas */
        [data-testid="stMetric"] { background-color: #202c33 !important; }
        [data-testid="stMetricValue"] { color: #00a884 !important; }
        [data-testid="stMetricLabel"] { color: #8696a0 !important; }

        /* Expanders */
        [data-testid="stExpander"] { background-color: #202c33 !important; border-color: #3b4a54 !important; }
        .streamlit-expanderHeader { background-color: #202c33 !important; color: #e9edef !important; }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg,#111b21 0%,#1a2530 60%,#202c33 100%) !important;
        }
        [data-testid="stSidebar"] .stButton > button {
            background: rgba(0,168,132,0.08) !important;
            border-color: rgba(0,168,132,0.2) !important;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background: rgba(0,168,132,0.2) !important;
            border-color: #00a884 !important;
        }

        /* Misc */
        hr { border-color: #3b4a54 !important; }
        .prob-bar-bg { background: #2a3942 !important; }
        .tooltip-info { color: #8696a0 !important; }
        ::-webkit-scrollbar-track { background: #111b21 !important; }
        ::-webkit-scrollbar-thumb { background: #3b4a54 !important; }

        /* Tela de Exames — tabela referencia e cards inline */
        .ref-table-wrap { background: #202c33 !important; border-left-color: #00a884 !important; }
        .ref-table-wrap table { background: #202c33 !important; }
        .ref-table-wrap thead tr { background: #2a3942 !important; }
        .ref-table-wrap thead th { color: #80cbc4 !important; }
        .ref-table-wrap tbody tr { background: #202c33 !important; border-color: #3b4a54 !important; }
        .ref-table-wrap tbody tr:nth-child(even) { background: #1e2d36 !important; }
        .ref-table-wrap td { color: #aebac1 !important; }
        .ref-table-wrap td b { color: #e9edef !important; }

        /* Cards de exame no consultar/editar */
        .exam-card { background: #202c33 !important; border-color: #3b4a54 !important; }
        .exam-tag  { background: #2a3942 !important; color: #aebac1 !important; }

        /* Form de adicionar exame */
        [data-testid="stForm"] { background: #202c33 !important; border-color: #3b4a54 !important; }

        /* Selectbox dentro de exames */
        [data-testid="stSelectbox"] > div > div { background: #2a3942 !important; color: #e9edef !important; }

        /* Numero inputs */
        [data-testid="stNumberInput"] input { background: #2a3942 !important; color: #e9edef !important; }

        /* Badges alerta/normal */
        .alerta-item { background: rgba(241,92,109,0.2) !important; color: #f15c6d !important; border-color: #f15c6d !important; }
        .normal-item { background: rgba(0,168,132,0.2) !important; color: #00a884 !important; border-color: #00a884 !important; }
        </style>""", unsafe_allow_html=True)

    _, _, col_right = st.columns([6, 1, 2])
    with col_right:
        inner_l, inner_r = st.columns([1, 1])
        with inner_l:
            dark_val = st.toggle(
                "Modo Escuro" if not st.session_state.dark_mode else "Modo Claro",
                value=st.session_state.dark_mode,
                key="topbar_dark"
            )
            if dark_val != st.session_state.dark_mode:
                st.session_state.dark_mode = dark_val
                st.rerun()
        with inner_r:
            if st.button("Conta", key="topbar_conta", use_container_width=True):
                st.session_state.pagina = "conta"
                st.rerun()

SVG_BANNER = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 160" width="100%" style="border-radius:16px;margin-bottom:24px;display:block;">
  <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#004d40"/><stop offset="100%" stop-color="#00897b"/></linearGradient></defs>
  <rect width="900" height="160" fill="url(#bg)" rx="16"/>
  <polyline points="0,110 80,110 110,70 140,140 170,50 200,120 230,110 900,110" fill="none" stroke="rgba(255,255,255,0.15)" stroke-width="2.5"/>
  <path d="M80,95 C60,78 45,68 45,55 C45,44 53,37 62,37 C70,37 77,42 80,50 C83,42 90,37 98,37 C107,37 115,44 115,55 C115,68 100,78 80,95Z" fill="#ef5350" opacity="0.9"/>
  <circle cx="195" cy="108" r="12" fill="#e0f2f1" opacity="0.85"/>
  <rect x="187" y="122" width="16" height="28" rx="5" fill="#e0f2f1" opacity="0.85"/>
  <line x1="187" y1="128" x2="175" y2="146" stroke="#e0f2f1" stroke-width="5" stroke-linecap="round" opacity="0.85"/>
  <line x1="203" y1="128" x2="215" y2="146" stroke="#e0f2f1" stroke-width="5" stroke-linecap="round" opacity="0.85"/>
  <circle cx="260" cy="118" r="10" fill="#e0f2f1" opacity="0.85"/>
  <rect x="253" y="130" width="14" height="22" rx="4" fill="#e0f2f1" opacity="0.85"/>
  <circle cx="325" cy="108" r="12" fill="#e0f2f1" opacity="0.85"/>
  <rect x="317" y="122" width="16" height="28" rx="5" fill="#e0f2f1" opacity="0.85"/>
  <path d="M170,95 Q260,45 350,95" fill="none" stroke="rgba(255,255,255,0.5)" stroke-width="5" stroke-linecap="round"/>
  <text x="400" y="72" font-family="Inter,sans-serif" font-size="30" fill="white" font-weight="700">Clinica</text>
  <text x="400" y="102" font-family="Inter,sans-serif" font-size="14" fill="rgba(255,255,255,0.75)">Plataforma de Saude - Diagnostico Clinico com IA</text>
  <text x="400" y="130" font-family="Inter,sans-serif" font-size="12" fill="rgba(255,255,255,0.5)">Random Forest  |  91% acuracia  |  2000 pacientes treinados</text>
</svg>"""

def gauge_risco(pct, titulo):
    cor = "#43a047" if pct < 34 else ("#fb8c00" if pct < 67 else "#e53935")
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=pct,
        number={"suffix":"%","font":{"size":28,"color":cor}},
        title={"text":titulo,"font":{"size":13,"color":"#546e7a"}},
        gauge={
            "axis":{"range":[0,100],"tickwidth":1,"tickcolor":"#cfd8dc"},
            "bar":{"color":cor,"thickness":0.25},
            "bgcolor":"white",
            "borderwidth":0,
            "steps":[
                {"range":[0,33],"color":"#e8f5e9"},
                {"range":[33,66],"color":"#fff8e1"},
                {"range":[66,100],"color":"#fde8e8"}
            ],
            "threshold":{"line":{"color":cor,"width":4},"thickness":0.75,"value":pct}
        }
    ))
    fig.update_layout(height=200,margin=dict(l=20,r=20,t=40,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)")
    return fig

def barra_prob(label, pct, cor):
    return f"""<div class="prob-bar-wrap">
    <div class="prob-bar-label">{label} — <b>{pct}%</b></div>
    <div class="prob-bar-bg"><div class="prob-bar-fill" style="width:{pct}%;background:{cor};"></div></div>
    </div>"""

def tela_login():
    _,col,_ = st.columns([1,1.4,1])
    with col:
        st.markdown(SVG_BANNER, unsafe_allow_html=True)
        st.markdown('<div class="login-wrap"><div class="login-title">Clinica</div><div class="login-sub">Plataforma de Saude - Diagnostico Clinico com IA</div></div>', unsafe_allow_html=True)
        aba1,aba2 = st.tabs(["Entrar","Criar Conta"])
        with aba1:
            with st.form("fl"):
                u=st.text_input("Usuario"); s=st.text_input("Senha",type="password")
                b=st.form_submit_button("Entrar no Sistema",type="primary",use_container_width=True)
            if b:
                if verificar_login(u,s): st.session_state.logado=True; st.session_state.usuario=u; st.session_state.pagina="menu"; st.rerun()
                else: st.error("Usuario ou senha incorretos.")
        with aba2:
            with st.form("fc"):
                nu=st.text_input("Novo usuario"); ns=st.text_input("Nova senha",type="password"); cs=st.text_input("Confirmar senha",type="password")
                bc=st.form_submit_button("Criar Conta",use_container_width=True)
            if bc:
                if ns!=cs: st.error("Senhas nao coincidem.")
                elif len(ns)<6: st.warning("Minimo 6 caracteres.")
                elif cadastrar_usuario(nu,ns): st.success("Conta criada! Faca login.")
                else: st.error("Usuario ja existe.")

NAV_ITEMS = [
    ("menu",           "Dashboard",        "dashboard"),
    ("pacientes",      "Pacientes",        "pacientes"),
    ("gestao_exames",  "Exames",           "exames"),
    ("config_exames",  "Config. Limites",  "config"),
    ("ia",             "Analise com IA",   "ia"),
    ("sobre",          "Sobre o Modelo",   "sobre"),
]

def menu_lateral():
    with st.sidebar:
        st.markdown(f"""<div style="text-align:center;padding:20px 0 10px 0;">
        <div style="font-size:2.8rem;">hospital</div>
        <div style="font-size:1.25rem;font-weight:700;color:#e0f2f1;margin-top:6px;">Clinica</div>
        <div style="font-size:0.75rem;color:#80cbc4;margin-top:2px;">Plataforma de Saude</div>
        </div><hr style="border-color:rgba(255,255,255,0.12);margin:10px 0 16px 0;">
        <div style="font-size:0.8rem;color:#80cbc4;padding:0 4px 14px 4px;">
        Ola, <b style="color:#e0f2f1;">{st.session_state.usuario}</b></div>""", unsafe_allow_html=True)
        for pag,label,_ in NAV_ITEMS:
            ativo = st.session_state.pagina == pag
            style = "background:rgba(255,255,255,0.18);border-color:rgba(255,255,255,0.4);" if ativo else ""
            if st.button(label, key=f"nav_{pag}", use_container_width=True):
                st.session_state.pagina=pag; st.rerun()
        st.markdown("<hr style='border-color:rgba(255,255,255,0.12);margin:16px 0;'>",unsafe_allow_html=True)

        if st.button("Minha Conta", use_container_width=True, key="nav_conta"):
            st.session_state.pagina="conta"; st.rerun()
        if st.button("Sair", use_container_width=True):
            st.session_state.logado=False; st.session_state.pagina="login"; st.rerun()

    # Menu 3 pontos fixo topo direito
    dark = st.session_state.get("dark_mode", False)
    tema_label = "Modo Claro" if dark else "Modo Escuro"
    usuario = st.session_state.get("usuario", "")


    # Toggle dark mode via botao oculto
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False

def tela_dashboard():
    render_topbar()
    st.markdown(SVG_BANNER, unsafe_allow_html=True)
    st.markdown('<div class="page-title">Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Visao geral do sistema</div>', unsafe_allow_html=True)
    p,e,a,m,b = contar_stats()
    c1,c2,c3,c4,c5 = st.columns(5)
    dados_stat = [
        (c1,p,"Pacientes","#00695c"),
        (c2,e,"Exames","#1565c0"),
        (c3,b,"Baixo Risco","#43a047"),
        (c4,m,"Medio Risco","#fb8c00"),
        (c5,a,"Alto Risco","#e53935"),
    ]
    for col,num,label,color in dados_stat:
        col.markdown(f'<div class="stat-box"><div class="stat-number" style="color:{color};">{num}</div><div class="stat-label">{label}</div></div>',unsafe_allow_html=True)
    st.markdown("<br>",unsafe_allow_html=True)
    if e > 0:
        ca,cb = st.columns(2)
        with ca:
            st.markdown('<div class="card"><h4 style="color:#004d40;margin:0 0 12px 0;">Distribuicao de Risco</h4></div>',unsafe_allow_html=True)
            fig_pie = go.Figure(go.Pie(
                labels=["Baixo Risco","Medio Risco","Alto Risco"],
                values=[b,m,a],
                hole=0.5,
                marker_colors=["#43a047","#fb8c00","#e53935"],
                textinfo="percent+label",
                textfont_size=13
            ))
            fig_pie.update_layout(height=280,margin=dict(l=10,r=10,t=10,b=10),paper_bgcolor="rgba(0,0,0,0)",showlegend=False)
            st.plotly_chart(fig_pie, use_container_width=True)
        with cb:
            st.markdown('<div class="card"><h4 style="color:#004d40;margin:0 0 12px 0;">Ultimos Exames</h4></div>',unsafe_allow_html=True)
            hist = historico_geral()
            if not hist.empty:
                cores_map = {"ALTO RISCO":"#fde8e8","MEDIO RISCO":"#fff8e1","BAIXO RISCO":"#e8f5e9"}
                for _,row in hist.head(8).iterrows():
                    cor = cores_map.get(row["resultado_ia"],"#f5f5f5")
                    st.markdown(f'<div style="background:{cor};border-radius:8px;padding:6px 12px;margin:4px 0;font-size:0.85rem;"><b>{row["nome"]}</b> — {row["resultado_ia"]} <span style="color:#90a4ae;float:right;">{str(row["data_exame"])[:16]}</span></div>',unsafe_allow_html=True)
    else:
        ca,cb = st.columns(2)
        with ca:
            st.markdown('<div class="card"><h4 style="color:#004d40;margin:0 0 12px 0;">Funcionalidades</h4><p style="color:#546e7a;font-size:0.9rem;line-height:1.8;margin:0;">Pacientes - Cadastro e listagem<br>Exames - Configurar limites de alerta<br>IA - Predicao de risco clinico<br>Estatisticas - Graficos e historico</p></div>',unsafe_allow_html=True)
        with cb:
            st.markdown('<div class="card"><h4 style="color:#004d40;margin:0 0 12px 0;">Modelo de IA</h4><p style="color:#546e7a;font-size:0.9rem;line-height:1.8;margin:0;">Random Forest - Acuracia 91%<br>Validacao cruzada k-fold (k=5)<br>3 classes: Baixo / Medio / Alto risco<br>2000 pacientes no treinamento</p></div>',unsafe_allow_html=True)

def tela_pacientes():
    render_topbar()
    dark = st.session_state.get('dark_mode', False)
    bg_card  = '#202c33' if dark else '#fff'
    bg_tag   = '#2a3942' if dark else '#f5f5f5'
    txt_main = '#e9edef' if dark else '#37474f'
    txt_sub  = '#8696a0' if dark else '#90a4ae'
    border_c = '#3b4a54' if dark else '#e0e0e0'
    st.markdown('<div class="page-title">Cadastro de Pacientes</div>',unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Registre e busque pacientes no sistema</div>',unsafe_allow_html=True)

    if "toast_pac" not in st.session_state:
        st.session_state.toast_pac = None

    with st.form("fp"):
        c1,c2,c3 = st.columns([3,1,1])
        with c1: nome = st.text_input("Nome completo do paciente")
        with c2: idade = st.number_input("Idade", min_value=1, max_value=120, value=30)
        with c3:
            st.markdown("<br>", unsafe_allow_html=True)
            btn = st.form_submit_button("Cadastrar", type="primary", use_container_width=True)

    if btn:
        if nome.strip():
            cadastrar_paciente(nome.strip(), int(idade))
            st.session_state.toast_pac = nome.strip()
            st.rerun()
        else:
            st.warning("Informe o nome do paciente.")

    if st.session_state.get("toast_pac"):
        n = st.session_state.toast_pac
        st.markdown(
            f'<div class="toast"><span class="toast-icon">&#10003;</span>'
            f'<div><div class="toast-title">Paciente registrado com sucesso</div>'
            f'<div class="toast-msg">{n} foi adicionado ao sistema</div></div></div>',
            unsafe_allow_html=True
        )
        st.session_state.toast_pac = None

    st.markdown("---")
    busca = st.text_input("Buscar paciente por nome", placeholder="Digite o nome para buscar...")
    df = buscar_pacientes(busca) if busca.strip() else listar_pacientes()

    if df.empty:
        st.info("Nenhum paciente encontrado.")
        return

    st.markdown(f"**{len(df)} paciente(s) encontrado(s)**")
    st.markdown("<br>", unsafe_allow_html=True)

    for _, row in df.iterrows():
        pid   = int(row["id"])
        pnome = row["nome"]
        pidade= int(row["idade"])

        with st.expander(f"  {pnome}   |   {pidade} anos   |   ID {pid}", expanded=False):
            hist = historico_exames(pid)

            col_info, col_hist = st.columns([1, 2])

            with col_info:
                st.markdown(f"""
                <div style="background:{bg_tag};border-radius:12px;padding:16px 20px;">
                    <div style="font-size:1.1rem;font-weight:700;color:#004d40;">{pnome}</div>
                    <div style="color:#607d8b;font-size:0.9rem;margin-top:4px;">Idade: <b>{pidade} anos</b></div>
                    <div style="color:#607d8b;font-size:0.9rem;">ID: <b>{pid}</b></div>
                    <div style="margin-top:10px;font-size:0.85rem;color:#00695c;font-weight:600;">
                        {len(hist)} exame(s) registrado(s)
                    </div>
                </div>
                """, unsafe_allow_html=True)

            with col_hist:
                if hist.empty:
                    st.info("Nenhum exame registrado para este paciente.")
                else:
                    ultimo = hist.iloc[0]
                    res = ultimo["Resultado"]
                    if res == "ALTO RISCO":   cor_res, bg_res = "#c62828", "#fde8e8"
                    elif res == "MEDIO RISCO": cor_res, bg_res = "#e65100", "#fff8e1"
                    else:                      cor_res, bg_res = "#2e7d32", "#e8f5e9"

                    st.markdown(f"""
                    <div style="background:{bg_card};border-radius:12px;padding:16px 20px;border-left:4px solid {cor_res};box-shadow:0 2px 8px rgba(0,0,0,0.07);">
                        <div style="font-size:0.78rem;color:{txt_sub};margin-bottom:8px;">ULTIMO EXAME — {str(ultimo["Data"])[:16]}</div>
                        <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:10px;">
                            <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:4px 10px;font-size:0.82rem;">
                                Glicose: <b>{ultimo["Glicose"]} mg/dL</b>
                            </span>
                            <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:4px 10px;font-size:0.82rem;">
                                Pressao: <b>{ultimo["Pressao"]} mmHg</b>
                            </span>
                            <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:4px 10px;font-size:0.82rem;">
                                IMC: <b>{ultimo["IMC"]}</b>
                            </span>
                            <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:4px 10px;font-size:0.82rem;">
                                Colesterol: <b>{ultimo["Colesterol"]} mg/dL</b>
                            </span>
                        </div>
                        <div style="background:{bg_res};color:{cor_res};border-radius:8px;padding:6px 14px;display:inline-block;font-weight:700;font-size:0.9rem;">
                            {res}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    if len(hist) > 1:
                        st.markdown("<br>", unsafe_allow_html=True)
                        st.markdown("**Historico completo**")
                        for _, ex in hist.iterrows():
                            r = ex["Resultado"]
                            c = "#fde8e8" if r=="ALTO RISCO" else ("#fff8e1" if r=="MEDIO RISCO" else "#e8f5e9")
                            tc = "#c62828" if r=="ALTO RISCO" else ("#e65100" if r=="MEDIO RISCO" else "#2e7d32")
                            st.markdown(f"""
                            <div style="background:{bg_card};border-radius:8px;padding:8px 14px;margin:4px 0;font-size:0.83rem;border:1px solid {border_c};display:flex;justify-content:space-between;align-items:center;">
                                <span style="color:{txt_sub};">{str(ex["Data"])[:16]}</span>
                                <span>Gli:<b>{ex["Glicose"]}</b> Pre:<b>{ex["Pressao"]}</b> IMC:<b>{ex["IMC"]}</b> Col:<b>{ex["Colesterol"]}</b></span>
                                <span style="background:{c};color:{tc};border-radius:6px;padding:2px 10px;font-weight:700;">{r}</span>
                            </div>
                            """, unsafe_allow_html=True)


def tela_config_exames():
    render_topbar()
    st.markdown('<div class="page-title">Gestao de Exames</div>',unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Configure os limites de alerta para cada indicador clinico</div>',unsafe_allow_html=True)
    df=listar_config_exames()
    cols=st.columns(2)
    for i,(_,row) in enumerate(df.iterrows()):
        with cols[i%2]:
            st.markdown(f'<div class="card" style="margin-bottom:16px;"><div style="font-weight:700;color:#004d40;font-size:1rem;margin:6px 0 2px 0;">{row["tipo_exame"]}</div><div style="color:#90a4ae;font-size:0.8rem;">Limite atual: <b style="color:#00897b;">{row["limite_alerta"]} {row["unidade"]}</b></div></div>',unsafe_allow_html=True)
            novo=st.number_input(f'Novo limite ({row["unidade"]})',value=float(row["limite_alerta"]),key=f'lim_{row["tipo_exame"]}')
            if st.button(f'Salvar {row["tipo_exame"]}',key=f'btn_{row["tipo_exame"]}',use_container_width=True):
                atualizar_limite(row["tipo_exame"],novo); st.success("Limite atualizado!"); st.rerun()

def tela_ia():
    render_topbar()
    st.markdown('<div class="page-title">Analise com IA</div>',unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Insira os dados clinicos e obtenha a predicao de risco</div>',unsafe_allow_html=True)
    modelo=carregar_modelo()
    if modelo is None:
        st.markdown('<div class="card card-danger"><b>Modelo nao encontrado</b><br><span style="color:#546e7a;">Execute pipeline_ml.py e salve como modelo_clinico.pkl</span></div>',unsafe_allow_html=True); return
    df_pac=listar_pacientes()
    if df_pac.empty: st.warning("Cadastre pacientes antes de lancar exames."); return
    opcoes={f"{r['nome']} (ID {r['id']}, {r['idade']} anos)":r for _,r in df_pac.iterrows()}

    col_sel, col_demo = st.columns([4,1])
    with col_sel: sel=st.selectbox("Selecione o paciente",list(opcoes.keys()))
    with col_demo:
        st.markdown("<br>",unsafe_allow_html=True)
        if st.button("Demo Alto Risco", use_container_width=True):
            st.session_state["demo"] = True
    pac=opcoes[sel]

    demo = st.session_state.get("demo", False)
    st.markdown("---")
    st.markdown('<div class="card"><h4 style="color:#004d40;margin:0 0 16px 0;">Dados do Exame</h4>', unsafe_allow_html=True)
    c1,c2,c3,c4=st.columns(4)
    with c1:
        gli=st.number_input("Glicose (mg/dL)",min_value=50.0,max_value=400.0,value=180.0 if demo else 100.0,step=0.5)
        st.markdown('<div class="tooltip-info">Normal: 70-99 mg/dL</div>',unsafe_allow_html=True)
    with c2:
        pre=st.number_input("Pressao (mmHg)",min_value=60.0,max_value=250.0,value=155.0 if demo else 120.0,step=0.5)
        st.markdown('<div class="tooltip-info">Normal: 90-120 mmHg</div>',unsafe_allow_html=True)
    with c3:
        imc=st.number_input("IMC (kg/m2)",min_value=10.0,max_value=60.0,value=34.0 if demo else 25.0,step=0.1)
        st.markdown('<div class="tooltip-info">Normal: 18.5-24.9 kg/m2</div>',unsafe_allow_html=True)
    with c4:
        col=st.number_input("Colesterol (mg/dL)",min_value=80.0,max_value=500.0,value=260.0 if demo else 190.0,step=0.5)
        st.markdown('<div class="tooltip-info">Normal: abaixo de 200 mg/dL</div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True)

    limites_db = listar_config_exames()
    alertas, normais = checar_alertas(gli,pre,imc,col,limites_db)
    if alertas:
        st.markdown("**Indicadores em Alerta:** " + " ".join([f'<span class="alerta-item">{a}</span>' for a in alertas]), unsafe_allow_html=True)
    if normais:
        st.markdown("**Indicadores Normais:** " + " ".join([f'<span class="normal-item">{n}</span>' for n in normais]), unsafe_allow_html=True)

    st.markdown("<br>",unsafe_allow_html=True)
    if st.button("Analisar Risco com IA",type="primary",use_container_width=True):
        st.session_state["demo"] = False
        res,probs=predizer_risco(modelo,int(pac["idade"]),gli,pre,imc,col)
        salvar_exame(int(pac["id"]),gli,pre,imc,col,res)
        st.markdown("---")

        if res=="ALTO RISCO": bc,cc,pulse="card-danger","badge-alto",' class="pulse"'
        elif res=="MEDIO RISCO": bc,cc,pulse="card-warning","badge-medio",""
        else: bc,cc,pulse="card-success","badge-baixo",""

        st.markdown(f'<div class="card {bc}" style="text-align:center;padding:32px;"><div style="font-size:2.8rem;margin-bottom:12px;"{pulse}>{res}</div><span class="badge {cc}">{res}</span><div style="color:#546e7a;font-size:0.9rem;margin-top:14px;">Paciente: <b>{pac["nome"]}</b> &nbsp;|&nbsp; Idade: <b>{pac["idade"]} anos</b></div></div>',unsafe_allow_html=True)

        st.markdown("<br>",unsafe_allow_html=True)
        g1,g2,g3 = st.columns(3)
        with g1: st.plotly_chart(gauge_risco(probs["Baixo Risco"],"Baixo Risco"), use_container_width=True)
        with g2: st.plotly_chart(gauge_risco(probs["Medio Risco"],"Medio Risco"), use_container_width=True)
        with g3: st.plotly_chart(gauge_risco(probs["Alto Risco"],"Alto Risco"), use_container_width=True)

        st.markdown("<br>**Probabilidades Detalhadas**",unsafe_allow_html=True)
        st.markdown(
            barra_prob("Baixo Risco", probs["Baixo Risco"], "#43a047") +
            barra_prob("Medio Risco", probs["Medio Risco"], "#fb8c00") +
            barra_prob("Alto Risco",  probs["Alto Risco"],  "#e53935"),
            unsafe_allow_html=True
        )

    st.markdown("---")
    st.markdown(f"**Historico de Exames — {pac['nome']}**")
    hist=historico_exames(int(pac["id"]))
    if hist.empty: st.info("Nenhum exame registrado.")
    else:
        if len(hist) > 1:
            fig_hist = px.line(hist.iloc[::-1], x="Data", y=["Glicose","Pressao","IMC","Colesterol"],
                title="Evolucao dos Indicadores", markers=True,
                color_discrete_map={"Glicose":"#e53935","Pressao":"#1565c0","IMC":"#fb8c00","Colesterol":"#7b1fa2"})
            fig_hist.update_layout(height=280,margin=dict(l=10,r=10,t=40,b=10),paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#f9fbe7",legend_title="Indicador")
            st.plotly_chart(fig_hist, use_container_width=True)
        st.dataframe(hist,use_container_width=True,hide_index=True)

def tela_gestao_exames():
    render_topbar()
    st.markdown('<div class="page-title">Gestao de Exames</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Adicione, edite, filtre e exclua exames dos pacientes</div>', unsafe_allow_html=True)

    aba1, aba2 = st.tabs(["Adicionar Exame", "Consultar / Editar Exames"])

    # ── ABA 1: Adicionar exame manualmente ──────────────────────────────────
    with aba1:
        # Mini tabela de referencia
        st.markdown("""
        <div class="ref-table-wrap" style="background:#fff;border-radius:14px;padding:16px 20px;margin-bottom:20px;box-shadow:0 2px 10px rgba(0,0,0,0.07);border-left:4px solid #00897b;">
            <div style="font-weight:700;color:#004d40;font-size:0.95rem;margin-bottom:10px;">Tabela de Referencia dos Valores Normais</div>
            <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
                <thead>
                    <tr style="background:#e0f2f1;">
                        <th style="padding:7px 12px;text-align:left;color:#004d40;border-radius:6px 0 0 0;">Indicador</th>
                        <th style="padding:7px 12px;text-align:center;color:#2e7d32;">Abaixo do Normal</th>
                        <th style="padding:7px 12px;text-align:center;color:#1565c0;">Normal</th>
                        <th style="padding:7px 12px;text-align:center;color:#e65100;">Elevado</th>
                        <th style="padding:7px 12px;text-align:center;color:#c62828;border-radius:0 6px 0 0;">Alto Risco</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom:1px solid #f0f0f0;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Glicose</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 70 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">70 - 99 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">100 - 125 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 126 mg/dL</td>
                    </tr>
                    <tr style="border-bottom:1px solid #f0f0f0;background:#fafafa;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Pressao</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 90 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">90 - 120 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">121 - 139 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 140 mmHg</td>
                    </tr>
                    <tr style="border-bottom:1px solid #f0f0f0;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">IMC</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 18.5</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">18.5 - 24.9</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">25.0 - 29.9</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 30.0</td>
                    </tr>
                    <tr>
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Colesterol</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 150 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">&lt; 200 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">200 - 239 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 240 mg/dL</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Novo Exame")
        df_pac = listar_pacientes()
        if df_pac.empty:
            st.warning("Cadastre pacientes primeiro."); return

        opcoes = {f"{r['nome']} (ID {r['id']}, {r['idade']} anos)": r for _, r in df_pac.iterrows()}
        sel = st.selectbox("Paciente", list(opcoes.keys()), key="add_pac")
        pac = opcoes[sel]

        st.markdown("<br>", unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        with c1:
            gli = st.number_input("Glicose (mg/dL)", min_value=50.0, max_value=400.0, value=100.0, step=0.5, key="add_gli")
            st.markdown('<div class="tooltip-info">Normal: 70-99 mg/dL</div>', unsafe_allow_html=True)
        with c2:
            pre = st.number_input("Pressao (mmHg)", min_value=60.0, max_value=250.0, value=120.0, step=0.5, key="add_pre")
            st.markdown('<div class="tooltip-info">Normal: 90-120 mmHg</div>', unsafe_allow_html=True)
        with c3:
            imc = st.number_input("IMC (kg/m2)", min_value=10.0, max_value=60.0, value=25.0, step=0.1, key="add_imc")
            st.markdown('<div class="tooltip-info">Normal: 18.5-24.9</div>', unsafe_allow_html=True)
        with c4:
            col = st.number_input("Colesterol (mg/dL)", min_value=80.0, max_value=500.0, value=190.0, step=0.5, key="add_col")
            st.markdown('<div class="tooltip-info">Normal: abaixo 200</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        res_manual = st.selectbox("Resultado (ou use IA abaixo)", ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"], key="add_res")

        ca, cb = st.columns(2)
        with ca:
            if st.button("Salvar Exame Manual", type="primary", use_container_width=True, key="btn_manual"):
                salvar_exame(int(pac["id"]), gli, pre, imc, col, res_manual)
                st.success(f"Exame de {pac['nome']} salvo como {res_manual}!")
                st.rerun()
        with cb:
            if st.button("Analisar com IA e Salvar", use_container_width=True, key="btn_ia_add"):
                modelo = carregar_modelo()
                if modelo:
                    res_ia, _ = predizer_risco(modelo, int(pac["idade"]), gli, pre, imc, col)
                    salvar_exame(int(pac["id"]), gli, pre, imc, col, res_ia)
                    if res_ia == "ALTO RISCO":   cor = "#fde8e8"; tc = "#c62828"
                    elif res_ia == "MEDIO RISCO": cor = "#fff8e1"; tc = "#e65100"
                    else:                          cor = "#e8f5e9"; tc = "#2e7d32"
                    st.markdown(f'<div style="background:{cor};color:{tc};border-radius:10px;padding:12px 20px;font-weight:700;font-size:1rem;margin-top:8px;">IA classificou: {res_ia}</div>', unsafe_allow_html=True)
                    st.rerun()
                else:
                    st.error("Modelo nao encontrado.")

    # ── ABA 2: Consultar / Editar / Excluir ─────────────────────────────────
    with aba2:
        st.markdown("#### Filtros")
        fc1, fc2, fc3 = st.columns([3,2,1])
        with fc1: filtro_nome = st.text_input("Filtrar por paciente", placeholder="Nome...", key="f_nome")
        with fc2: filtro_res  = st.selectbox("Resultado", ["Todos","BAIXO RISCO","MEDIO RISCO","ALTO RISCO"], key="f_res")
        with fc3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Limpar", use_container_width=True, key="f_clear"):
                st.rerun()

        df_ex = listar_todos_exames(filtro_nome, filtro_res)

        if df_ex.empty:
            st.info("Nenhum exame encontrado com esses filtros.")
        else:
            cores_res = {"ALTO RISCO":("#fde8e8","#c62828"), "MEDIO RISCO":("#fff8e1","#e65100"), "BAIXO RISCO":("#e8f5e9","#2e7d32")}
            st.markdown(f"**{len(df_ex)} exame(s) encontrado(s)**")
            st.markdown("<br>", unsafe_allow_html=True)

            for _, ex in df_ex.iterrows():
                eid = int(ex["id"])
                bg, tc = cores_res.get(ex["resultado_ia"], ("#f5f5f5","#546e7a"))

                with st.expander(f"{ex['nome']}  |  {str(ex['data_exame'])[:16]}  |  {ex['resultado_ia']}", expanded=False):
                    st.markdown(f"""
                    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;">
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Glicose: <b>{ex['glicose']} mg/dL</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Pressao: <b>{ex['pressao']} mmHg</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">IMC: <b>{ex['imc']}</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Colesterol: <b>{ex['colesterol']} mg/dL</b></span>
                        <span style="background:{bg};color:{tc};border-radius:8px;padding:5px 12px;font-size:0.85rem;font-weight:700;">{ex['resultado_ia']}</span>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("**Editar exame**")
                    e1,e2,e3,e4 = st.columns(4)
                    with e1: ng = st.number_input("Glicose", value=float(ex["glicose"]), key=f"eg_{eid}", step=0.5)
                    with e2: np_ = st.number_input("Pressao", value=float(ex["pressao"]), key=f"ep_{eid}", step=0.5)
                    with e3: ni = st.number_input("IMC", value=float(ex["imc"]), key=f"ei_{eid}", step=0.1)
                    with e4: nc = st.number_input("Colesterol", value=float(ex["colesterol"]), key=f"ec_{eid}", step=0.5)
                    nr = st.selectbox("Resultado", ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"],
                                      index=["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"].index(ex["resultado_ia"]) if ex["resultado_ia"] in ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"] else 0,
                                      key=f"er_{eid}")

                    btn_e1, btn_e2, btn_e3 = st.columns(3)
                    with btn_e1:
                        if st.button("Salvar Edicao", key=f"save_{eid}", use_container_width=True, type="primary"):
                            atualizar_exame(eid, ng, np_, ni, nc, nr)
                            st.success("Exame atualizado!"); st.rerun()
                    with btn_e2:
                        if st.button("Recalcular com IA", key=f"ia_{eid}", use_container_width=True):
                            modelo = carregar_modelo()
                            if modelo:
                                pac_row = listar_pacientes()
                                pac_row = pac_row[pac_row["nome"] == ex["nome"]]
                                idade_pac = int(pac_row.iloc[0]["idade"]) if not pac_row.empty else 40
                                res_novo, _ = predizer_risco(modelo, idade_pac, ng, np_, ni, nc)
                                atualizar_exame(eid, ng, np_, ni, nc, res_novo)
                                st.success(f"IA recalculou: {res_novo}"); st.rerun()
                    with btn_e3:
                        if st.button("Excluir Exame", key=f"del_{eid}", use_container_width=True):
                            deletar_exame(eid)
                            st.warning("Exame excluido."); st.rerun()

def tela_gestao_exames():
    dark = st.session_state.get("dark_mode", False)
    # Cores adaptativas
    bg_card   = "#202c33" if dark else "#fff"
    bg_tag    = "#2a3942" if dark else "#f5f5f5"
    txt_main  = "#e9edef" if dark else "#37474f"
    txt_sub   = "#8696a0" if dark else "#90a4ae"
    border_c  = "#3b4a54" if dark else "#e0e0e0"
    bg_header = "#2a3942" if dark else "#f5f5f5"
    st.markdown('<div class="page-title">Gestao de Exames</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Adicione, edite, filtre e exclua exames dos pacientes</div>', unsafe_allow_html=True)

    aba1, aba2 = st.tabs(["Adicionar Exame", "Consultar / Editar Exames"])

    # ── ABA 1: Adicionar exame manualmente ──────────────────────────────────
    with aba1:
        # Mini tabela de referencia
        st.markdown("""
        <div class="ref-table-wrap" style="background:#fff;border-radius:14px;padding:16px 20px;margin-bottom:20px;box-shadow:0 2px 10px rgba(0,0,0,0.07);border-left:4px solid #00897b;">
            <div style="font-weight:700;color:#004d40;font-size:0.95rem;margin-bottom:10px;">Tabela de Referencia dos Valores Normais</div>
            <table style="width:100%;border-collapse:collapse;font-size:0.85rem;">
                <thead>
                    <tr style="background:#e0f2f1;">
                        <th style="padding:7px 12px;text-align:left;color:#004d40;border-radius:6px 0 0 0;">Indicador</th>
                        <th style="padding:7px 12px;text-align:center;color:#2e7d32;">Abaixo do Normal</th>
                        <th style="padding:7px 12px;text-align:center;color:#1565c0;">Normal</th>
                        <th style="padding:7px 12px;text-align:center;color:#e65100;">Elevado</th>
                        <th style="padding:7px 12px;text-align:center;color:#c62828;border-radius:0 6px 0 0;">Alto Risco</th>
                    </tr>
                </thead>
                <tbody>
                    <tr style="border-bottom:1px solid #f0f0f0;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Glicose</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 70 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">70 - 99 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">100 - 125 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 126 mg/dL</td>
                    </tr>
                    <tr style="border-bottom:1px solid #f0f0f0;background:#fafafa;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Pressao</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 90 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">90 - 120 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">121 - 139 mmHg</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 140 mmHg</td>
                    </tr>
                    <tr style="border-bottom:1px solid #f0f0f0;">
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">IMC</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 18.5</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">18.5 - 24.9</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">25.0 - 29.9</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 30.0</td>
                    </tr>
                    <tr>
                        <td style="padding:7px 12px;font-weight:600;color:#37474f;">Colesterol</td>
                        <td style="padding:7px 12px;text-align:center;color:#1565c0;">&lt; 150 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;background:#e8f5e9;color:#2e7d32;font-weight:600;">&lt; 200 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#e65100;">200 - 239 mg/dL</td>
                        <td style="padding:7px 12px;text-align:center;color:#c62828;font-weight:600;">&ge; 240 mg/dL</td>
                    </tr>
                </tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("#### Novo Exame")
        df_pac = listar_pacientes()
        if df_pac.empty:
            st.warning("Cadastre pacientes primeiro."); return

        opcoes = {f"{r['nome']} (ID {r['id']}, {r['idade']} anos)": r for _, r in df_pac.iterrows()}
        sel = st.selectbox("Paciente", list(opcoes.keys()), key="add_pac")
        pac = opcoes[sel]

        st.markdown("<br>", unsafe_allow_html=True)
        c1,c2,c3,c4 = st.columns(4)
        with c1:
            gli = st.number_input("Glicose (mg/dL)", min_value=50.0, max_value=400.0, value=100.0, step=0.5, key="add_gli")
            st.markdown('<div class="tooltip-info">Normal: 70-99 mg/dL</div>', unsafe_allow_html=True)
        with c2:
            pre = st.number_input("Pressao (mmHg)", min_value=60.0, max_value=250.0, value=120.0, step=0.5, key="add_pre")
            st.markdown('<div class="tooltip-info">Normal: 90-120 mmHg</div>', unsafe_allow_html=True)
        with c3:
            imc = st.number_input("IMC (kg/m2)", min_value=10.0, max_value=60.0, value=25.0, step=0.1, key="add_imc")
            st.markdown('<div class="tooltip-info">Normal: 18.5-24.9</div>', unsafe_allow_html=True)
        with c4:
            col = st.number_input("Colesterol (mg/dL)", min_value=80.0, max_value=500.0, value=190.0, step=0.5, key="add_col")
            st.markdown('<div class="tooltip-info">Normal: abaixo 200</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        res_manual = st.selectbox("Resultado (ou use IA abaixo)", ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"], key="add_res")

        ca, cb = st.columns(2)
        with ca:
            if st.button("Salvar Exame Manual", type="primary", use_container_width=True, key="btn_manual"):
                salvar_exame(int(pac["id"]), gli, pre, imc, col, res_manual)
                st.success(f"Exame de {pac['nome']} salvo como {res_manual}!")
                st.rerun()
        with cb:
            if st.button("Analisar com IA e Salvar", use_container_width=True, key="btn_ia_add"):
                modelo = carregar_modelo()
                if modelo:
                    res_ia, _ = predizer_risco(modelo, int(pac["idade"]), gli, pre, imc, col)
                    salvar_exame(int(pac["id"]), gli, pre, imc, col, res_ia)
                    if res_ia == "ALTO RISCO":   cor = "#fde8e8"; tc = "#c62828"
                    elif res_ia == "MEDIO RISCO": cor = "#fff8e1"; tc = "#e65100"
                    else:                          cor = "#e8f5e9"; tc = "#2e7d32"
                    st.markdown(f'<div style="background:{cor};color:{tc};border-radius:10px;padding:12px 20px;font-weight:700;font-size:1rem;margin-top:8px;">IA classificou: {res_ia}</div>', unsafe_allow_html=True)
                    st.rerun()
                else:
                    st.error("Modelo nao encontrado.")

    # ── ABA 2: Consultar / Editar / Excluir ─────────────────────────────────
    with aba2:
        st.markdown("#### Filtros")
        fc1, fc2, fc3 = st.columns([3,2,1])
        with fc1: filtro_nome = st.text_input("Filtrar por paciente", placeholder="Nome...", key="f_nome")
        with fc2: filtro_res  = st.selectbox("Resultado", ["Todos","BAIXO RISCO","MEDIO RISCO","ALTO RISCO"], key="f_res")
        with fc3:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("Limpar", use_container_width=True, key="f_clear"):
                st.rerun()

        df_ex = listar_todos_exames(filtro_nome, filtro_res)

        if df_ex.empty:
            st.info("Nenhum exame encontrado com esses filtros.")
        else:
            cores_res = {"ALTO RISCO":("#fde8e8","#c62828"), "MEDIO RISCO":("#fff8e1","#e65100"), "BAIXO RISCO":("#e8f5e9","#2e7d32")}
            st.markdown(f"**{len(df_ex)} exame(s) encontrado(s)**")
            st.markdown("<br>", unsafe_allow_html=True)

            for _, ex in df_ex.iterrows():
                eid = int(ex["id"])
                bg, tc = cores_res.get(ex["resultado_ia"], ("#f5f5f5","#546e7a"))

                with st.expander(f"{ex['nome']}  |  {str(ex['data_exame'])[:16]}  |  {ex['resultado_ia']}", expanded=False):
                    st.markdown(f"""
                    <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px;">
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Glicose: <b>{ex['glicose']} mg/dL</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Pressao: <b>{ex['pressao']} mmHg</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">IMC: <b>{ex['imc']}</b></span>
                        <span style="background:{bg_tag};color:{txt_main};border-radius:8px;padding:5px 12px;font-size:0.85rem;">Colesterol: <b>{ex['colesterol']} mg/dL</b></span>
                        <span style="background:{bg};color:{tc};border-radius:8px;padding:5px 12px;font-size:0.85rem;font-weight:700;">{ex['resultado_ia']}</span>
                    </div>
                    """, unsafe_allow_html=True)

                    st.markdown("**Editar exame**")
                    e1,e2,e3,e4 = st.columns(4)
                    with e1: ng = st.number_input("Glicose", value=float(ex["glicose"]), key=f"eg_{eid}", step=0.5)
                    with e2: np_ = st.number_input("Pressao", value=float(ex["pressao"]), key=f"ep_{eid}", step=0.5)
                    with e3: ni = st.number_input("IMC", value=float(ex["imc"]), key=f"ei_{eid}", step=0.1)
                    with e4: nc = st.number_input("Colesterol", value=float(ex["colesterol"]), key=f"ec_{eid}", step=0.5)
                    nr = st.selectbox("Resultado", ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"],
                                      index=["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"].index(ex["resultado_ia"]) if ex["resultado_ia"] in ["BAIXO RISCO","MEDIO RISCO","ALTO RISCO"] else 0,
                                      key=f"er_{eid}")

                    btn_e1, btn_e2, btn_e3 = st.columns(3)
                    with btn_e1:
                        if st.button("Salvar Edicao", key=f"save_{eid}", use_container_width=True, type="primary"):
                            atualizar_exame(eid, ng, np_, ni, nc, nr)
                            st.success("Exame atualizado!"); st.rerun()
                    with btn_e2:
                        if st.button("Recalcular com IA", key=f"ia_{eid}", use_container_width=True):
                            modelo = carregar_modelo()
                            if modelo:
                                pac_row = listar_pacientes()
                                pac_row = pac_row[pac_row["nome"] == ex["nome"]]
                                idade_pac = int(pac_row.iloc[0]["idade"]) if not pac_row.empty else 40
                                res_novo, _ = predizer_risco(modelo, idade_pac, ng, np_, ni, nc)
                                atualizar_exame(eid, ng, np_, ni, nc, res_novo)
                                st.success(f"IA recalculou: {res_novo}"); st.rerun()
                    with btn_e3:
                        if st.button("Excluir Exame", key=f"del_{eid}", use_container_width=True):
                            deletar_exame(eid)
                            st.warning("Exame excluido."); st.rerun()

def tela_sobre():
    render_topbar()
    st.markdown('<div class="page-title">Sobre o Modelo de IA</div>',unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Detalhes tecnicos do algoritmo de Machine Learning</div>',unsafe_allow_html=True)
    c1,c2,c3 = st.columns(3)
    c1.markdown('<div class="stat-box"><div class="stat-number">91%</div><div class="stat-label">Acuracia</div></div>',unsafe_allow_html=True)
    c2.markdown('<div class="stat-box"><div class="stat-number">2000</div><div class="stat-label">Pacientes Treinados</div></div>',unsafe_allow_html=True)
    c3.markdown('<div class="stat-box"><div class="stat-number">3</div><div class="stat-label">Classes de Risco</div></div>',unsafe_allow_html=True)
    st.markdown("<br>",unsafe_allow_html=True)
    ca,cb = st.columns(2)
    with ca:
        st.markdown("""<div class="card"><h4 style="color:#004d40;">Random Forest</h4>
        <p style="color:#546e7a;font-size:0.9rem;line-height:1.8;">
        O Random Forest e um algoritmo de ensemble que combina multiplas arvores de decisao.<br><br>
        <b>Como funciona:</b><br>
        1. Cria 100 arvores de decisao com amostras aleatorias<br>
        2. Cada arvore vota em uma classe de risco<br>
        3. A classe com mais votos e o resultado final<br><br>
        <b>Vantagens:</b> Alta acuracia, resistente a overfitting, lida bem com dados desbalanceados.
        </p></div>""", unsafe_allow_html=True)
    with cb:
        st.markdown("""<div class="card"><h4 style="color:#004d40;">Metricas de Avaliacao</h4>
        <p style="color:#546e7a;font-size:0.9rem;line-height:1.8;">
        <b>Acuracia:</b> 91% — proporção de predicoes corretas<br>
        <b>Precisao:</b> 91.3% — quando diz alto risco, acerta<br>
        <b>Recall:</b> 91% — detecta os casos de alto risco<br>
        <b>F1-Score:</b> 90.8% — media harmonica precisao/recall<br>
        <b>Validacao:</b> K-Fold cruzada com k=5<br><br>
        <b>Features usadas:</b> Idade, Glicose, Pressao, IMC, Colesterol
        </p></div>""", unsafe_allow_html=True)
    st.markdown("""<div class="card"><h4 style="color:#004d40;">Fluxo do Pipeline</h4>
    <p style="color:#546e7a;font-size:0.9rem;line-height:1.8;">
    <b>1. Geracao de Dados</b> — 2000 registros sinteticos com regras clinicas reais<br>
    <b>2. Pre-processamento</b> — StandardScaler para normalizar as features<br>
    <b>3. Divisao</b> — 80% treino / 20% teste com estratificacao<br>
    <b>4. Treinamento</b> — Random Forest, Regressao Logistica e KNN comparados<br>
    <b>5. Selecao</b> — Random Forest venceu com 91% de acuracia<br>
    <b>6. Deploy</b> — Modelo salvo em .pkl e carregado nesta interface
    </p></div>""", unsafe_allow_html=True)


def tela_conta():
    render_topbar()
    st.markdown('<div class="page-title">Minha Conta</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Informacoes da sua conta</div>', unsafe_allow_html=True)

    usuario = st.session_state.get("usuario","")
    conn = get_conn(); cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM usuarios"); total_users = cur.fetchone()[0]
    conn.close()

    st.markdown(f"""
    <div class="card" style="max-width:480px;">
        <div style="display:flex;align-items:center;gap:16px;margin-bottom:20px;">
            <div style="background:#e0f2f1;border-radius:50%;width:56px;height:56px;
                display:flex;align-items:center;justify-content:center;font-size:1.8rem;">
                &#128100;
            </div>
            <div>
                <div style="font-size:1.2rem;font-weight:700;color:#004d40;">{usuario}</div>
                <div style="font-size:0.82rem;color:#90a4ae;">Administrador</div>
            </div>
        </div>
        <hr style="border-color:#e0f2f1;margin:0 0 16px 0;">
        <div style="font-size:0.88rem;color:#546e7a;line-height:2;">
            <div>&#128203; &nbsp;Usuario: <b style="color:#004d40;">{usuario}</b></div>
            <div>&#128274; &nbsp;Senha: <b style="color:#004d40;">••••••••</b></div>
            <div>&#128101; &nbsp;Total de usuarios: <b style="color:#004d40;">{total_users}</b></div>
            <div>&#9989; &nbsp;Status: <b style="color:#2e7d32;">Sessao ativa</b></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Alterar Senha**")
    with st.form("form_senha"):
        s_atual = st.text_input("Senha atual", type="password")
        s_nova  = st.text_input("Nova senha", type="password")
        s_conf  = st.text_input("Confirmar nova senha", type="password")
        btn_s   = st.form_submit_button("Salvar Nova Senha", type="primary")
    if btn_s:
        if not verificar_login(usuario, s_atual):
            st.error("Senha atual incorreta.")
        elif s_nova != s_conf:
            st.error("As senhas nao coincidem.")
        elif len(s_nova) < 6:
            st.warning("Minimo 6 caracteres.")
        else:
            import bcrypt as _bc
            h = _bc.hashpw(s_nova.encode(), _bc.gensalt()).decode()
            conn = get_conn()
            conn.execute("UPDATE usuarios SET password=? WHERE user=?", (h, usuario))
            conn.commit(); conn.close()
            st.success("Senha alterada com sucesso!")

def main():
    if not st.session_state.logado: tela_login(); return
    menu_lateral()
    pag=st.session_state.pagina
    if pag=="menu": tela_dashboard()
    elif pag=="pacientes": tela_pacientes()
    elif pag=="gestao_exames": tela_gestao_exames()
    elif pag=="config_exames": tela_config_exames()
    elif pag=="ia": tela_ia()
    elif pag=="sobre": tela_sobre()
    elif pag=="conta": tela_conta()

if __name__=="__main__": main()
