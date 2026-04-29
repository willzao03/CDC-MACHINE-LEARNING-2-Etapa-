"""
app.py
Projeto: Sistema de Diagnóstico Clínico - Biomedicina
FASE 3 - Interface Streamlit completa

Telas:
  1. Login
  2. Menu Principal
  3. Cadastro de Pacientes
  4. Gestão de Exames (configurar limites de alerta)
  5. Lançamento de Resultados e IA (predição de risco)

Execução no Google Colab via túnel ngrok (ver colab_runner.py)
"""

import streamlit as st
import sqlite3
import pandas as pd
import joblib
import bcrypt
import os
from datetime import datetime

# ─────────────────────────────────────────────
# CONFIGURAÇÕES GERAIS
# ─────────────────────────────────────────────
DB_PATH    = "clinica.db"
MODEL_PATH = "modelo_clinico.pkl"   # gerado pelo pipeline_ml.py com joblib.dump

st.set_page_config(
    page_title="Sistema de Diagnóstico Clínico",
    page_icon="🏥",
    layout="centered"
)

# ─────────────────────────────────────────────
# FUNÇÕES AUXILIARES DE BANCO DE DADOS
# ─────────────────────────────────────────────

def get_conn():
    """Retorna conexão com o banco SQLite."""
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def verificar_login(user: str, password: str) -> bool:
    """Valida usuário e senha contra o banco de dados."""
    conn = get_conn()
    cur  = conn.cursor()
    cur.execute("SELECT password FROM usuarios WHERE user = ?", (user,))
    row = cur.fetchone()
    conn.close()
    if row is None:
        return False
    return bcrypt.checkpw(password.encode(), row[0].encode())


def cadastrar_usuario(user: str, password: str) -> bool:
    """Cadastra novo usuário. Retorna False se já existir."""
    try:
        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        conn = get_conn()
        conn.execute("INSERT INTO usuarios (user, password) VALUES (?, ?)", (user, hashed))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False


def listar_pacientes() -> pd.DataFrame:
    conn = get_conn()
    df   = pd.read_sql("SELECT id, nome, idade FROM pacientes ORDER BY nome", conn)
    conn.close()
    return df


def cadastrar_paciente(nome: str, idade: int):
    conn = get_conn()
    conn.execute("INSERT INTO pacientes (nome, idade) VALUES (?, ?)", (nome, idade))
    conn.commit()
    conn.close()


def listar_config_exames() -> pd.DataFrame:
    conn = get_conn()
    df   = pd.read_sql("SELECT * FROM config_exames ORDER BY tipo_exame", conn)
    conn.close()
    return df


def atualizar_limite(tipo_exame: str, novo_limite: float):
    conn = get_conn()
    conn.execute(
        "UPDATE config_exames SET limite_alerta = ? WHERE tipo_exame = ?",
        (novo_limite, tipo_exame)
    )
    conn.commit()
    conn.close()


def salvar_exame(id_paciente: int, glicose: float, pressao: float,
                 imc: float, colesterol: float, resultado_ia: str):
    conn = get_conn()
    conn.execute("""
        INSERT INTO exames (id_paciente, glicose, pressao, imc, colesterol, resultado_ia)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (id_paciente, glicose, pressao, imc, colesterol, resultado_ia))
    conn.commit()
    conn.close()


def historico_exames(id_paciente: int) -> pd.DataFrame:
    conn = get_conn()
    df   = pd.read_sql("""
        SELECT data_exame, glicose, pressao, imc, colesterol, resultado_ia
        FROM exames
        WHERE id_paciente = ?
        ORDER BY data_exame DESC
    """, conn, params=(id_paciente,))
    conn.close()
    return df


# ─────────────────────────────────────────────
# CARREGAMENTO DO MODELO
# ─────────────────────────────────────────────

@st.cache_resource
def carregar_modelo():
    """Carrega o modelo .pkl treinado. Retorna None se não encontrado."""
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None


def predizer_risco(modelo, idade, glicose, pressao, imc, colesterol) -> tuple:
    """
    Retorna (classe_texto, probabilidades_dict).
    classe_texto: 'BAIXO RISCO' | 'MÉDIO RISCO' | 'ALTO RISCO'
    """
    entrada = pd.DataFrame([{
        "idade": idade, "glicose": glicose,
        "pressao": pressao, "imc": imc, "colesterol": colesterol
    }])
    classe = modelo.predict(entrada)[0]
    probs  = modelo.predict_proba(entrada)[0]
    mapa   = {0: "BAIXO RISCO", 1: "MÉDIO RISCO", 2: "ALTO RISCO"}
    prob_dict = {
        "Baixo Risco":  round(float(probs[0]) * 100, 1),
        "Médio Risco":  round(float(probs[1]) * 100, 1),
        "Alto Risco":   round(float(probs[2]) * 100, 1),
    }
    return mapa[int(classe)], prob_dict


# ─────────────────────────────────────────────
# ESTADO DE SESSÃO
# ─────────────────────────────────────────────

if "logado" not in st.session_state:
    st.session_state.logado   = False
    st.session_state.usuario  = ""
    st.session_state.pagina   = "login"


# ─────────────────────────────────────────────
# TELA 1 — LOGIN
# ─────────────────────────────────────────────

def tela_login():
    st.title("🏥 Sistema de Diagnóstico Clínico")
    st.subheader("Acesso Restrito")

    aba_login, aba_cadastro = st.tabs(["Entrar", "Criar Conta"])

    # --- Login ---
    with aba_login:
        with st.form("form_login"):
            user  = st.text_input("Usuário")
            senha = st.text_input("Senha", type="password")
            btn   = st.form_submit_button("Entrar")

        if btn:
            if verificar_login(user, senha):
                st.session_state.logado  = True
                st.session_state.usuario = user
                st.session_state.pagina  = "menu"
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos.")

    # --- Cadastro de novo usuário ---
    with aba_cadastro:
        with st.form("form_cadastro"):
            novo_user  = st.text_input("Novo usuário")
            nova_senha = st.text_input("Nova senha", type="password")
            conf_senha = st.text_input("Confirmar senha", type="password")
            btn_cad    = st.form_submit_button("Cadastrar")

        if btn_cad:
            if nova_senha != conf_senha:
                st.error("As senhas não coincidem.")
            elif len(nova_senha) < 6:
                st.warning("A senha deve ter pelo menos 6 caracteres.")
            elif cadastrar_usuario(novo_user, nova_senha):
                st.success("Usuário cadastrado! Faça login na aba 'Entrar'.")
            else:
                st.error("Usuário já existe.")


# ─────────────────────────────────────────────
# TELA 2 — MENU PRINCIPAL (barra lateral)
# ─────────────────────────────────────────────

def menu_lateral():
    with st.sidebar:
        st.markdown(f"👤 **{st.session_state.usuario}**")
        st.divider()
        opcoes = {
            "🏠 Início":                "menu",
            "👥 Cadastro de Pacientes": "pacientes",
            "🔬 Gestão de Exames":      "config_exames",
            "🤖 Lançar Resultado / IA": "ia",
        }
        for label, pagina in opcoes.items():
            if st.button(label, use_container_width=True):
                st.session_state.pagina = pagina
                st.rerun()
        st.divider()
        if st.button("🚪 Sair", use_container_width=True):
            st.session_state.logado  = False
            st.session_state.pagina  = "login"
            st.rerun()


# ─────────────────────────────────────────────
# TELA 3 — CADASTRO DE PACIENTES
# ─────────────────────────────────────────────

def tela_pacientes():
    st.header("👥 Cadastro de Pacientes")

    with st.form("form_paciente"):
        nome  = st.text_input("Nome do paciente")
        idade = st.number_input("Idade", min_value=1, max_value=120, value=30)
        btn   = st.form_submit_button("Cadastrar")

    if btn:
        if nome.strip():
            cadastrar_paciente(nome.strip(), int(idade))
            st.success(f"Paciente '{nome}' cadastrado com sucesso!")
        else:
            st.warning("Informe o nome do paciente.")

    st.divider()
    st.subheader("Pacientes Cadastrados")
    df = listar_pacientes()
    if df.empty:
        st.info("Nenhum paciente cadastrado ainda.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────
# TELA 4 — GESTÃO DE EXAMES (limites de alerta)
# ─────────────────────────────────────────────

def tela_config_exames():
    st.header("🔬 Gestão de Exames")
    st.caption("Configure os limites a partir dos quais cada indicador é considerado alerta.")

    df = listar_config_exames()

    for _, row in df.iterrows():
        with st.expander(f"{row['tipo_exame']}  —  limite atual: {row['limite_alerta']} {row['unidade']}"):
            novo = st.number_input(
                f"Novo limite para {row['tipo_exame']} ({row['unidade']})",
                value=float(row["limite_alerta"]),
                key=f"limite_{row['tipo_exame']}"
            )
            if st.button(f"Salvar {row['tipo_exame']}", key=f"btn_{row['tipo_exame']}"):
                atualizar_limite(row["tipo_exame"], novo)
                st.success("Limite atualizado!")
                st.rerun()


# ─────────────────────────────────────────────
# TELA 5 — LANÇAMENTO DE RESULTADOS E IA
# ─────────────────────────────────────────────

def tela_ia():
    st.header("🤖 Lançamento de Resultados e IA")

    modelo = carregar_modelo()
    if modelo is None:
        st.error(
            f"Modelo '{MODEL_PATH}' não encontrado. "
            "Execute o pipeline_ml.py e salve o modelo com joblib.dump()."
        )
        st.code("""
# Adicione ao final do pipeline_ml.py:
import joblib
joblib.dump(melhor['modelo'], 'modelo_clinico.pkl')
print("Modelo salvo!")
        """)
        return

    # Seleção do paciente
    df_pac = listar_pacientes()
    if df_pac.empty:
        st.warning("Cadastre pacientes antes de lançar exames.")
        return

    opcoes_pac = {f"{r['nome']} (id {r['id']})": r for _, r in df_pac.iterrows()}
    sel = st.selectbox("Selecione o paciente", list(opcoes_pac.keys()))
    paciente = opcoes_pac[sel]

    st.divider()
    st.subheader("Dados do Exame")

    col1, col2 = st.columns(2)
    with col1:
        glicose    = st.number_input("Glicose (mg/dL)",    min_value=50.0,  max_value=400.0, value=100.0, step=0.5)
        pressao    = st.number_input("Pressão (mmHg)",     min_value=60.0,  max_value=250.0, value=120.0, step=0.5)
    with col2:
        imc        = st.number_input("IMC (kg/m²)",        min_value=10.0,  max_value=60.0,  value=25.0,  step=0.1)
        colesterol = st.number_input("Colesterol (mg/dL)", min_value=80.0,  max_value=500.0, value=190.0, step=0.5)

    if st.button("🔍 Analisar Risco com IA", type="primary"):
        resultado, probs = predizer_risco(
            modelo, int(paciente["idade"]),
            glicose, pressao, imc, colesterol
        )

        # Salva no banco
        salvar_exame(int(paciente["id"]), glicose, pressao, imc, colesterol, resultado)

        # Exibe resultado com destaque visual
        st.divider()
        st.subheader("Resultado da Análise")

        if resultado == "ALTO RISCO":
            st.error(f"⚠️  {resultado}", icon="🚨")
        elif resultado == "MÉDIO RISCO":
            st.warning(f"⚡  {resultado}", icon="⚠️")
        else:
            st.success(f"✅  {resultado}", icon="✅")

        # Probabilidades
        st.subheader("Probabilidades por Classe")
        col_a, col_b, col_c = st.columns(3)
        col_a.metric("Baixo Risco",  f"{probs['Baixo Risco']}%")
        col_b.metric("Médio Risco",  f"{probs['Médio Risco']}%")
        col_c.metric("Alto Risco",   f"{probs['Alto Risco']}%")

    # Histórico do paciente
    st.divider()
    st.subheader(f"Histórico de Exames — {paciente['nome']}")
    hist = historico_exames(int(paciente["id"]))
    if hist.empty:
        st.info("Nenhum exame registrado para este paciente.")
    else:
        st.dataframe(hist, use_container_width=True, hide_index=True)


# ─────────────────────────────────────────────
# ROTEADOR PRINCIPAL
# ─────────────────────────────────────────────

def main():
    if not st.session_state.logado:
        tela_login()
        return

    menu_lateral()

    pagina = st.session_state.pagina

    if pagina == "menu":
        st.title("🏥 Sistema de Diagnóstico Clínico")
        st.markdown("""
        Bem-vindo ao sistema de triagem de riscos clínicos.

        Use o menu lateral para navegar entre as funcionalidades:

        | Tela | Descrição |
        |---|---|
        | 👥 Cadastro de Pacientes | Registra novos pacientes no banco de dados |
        | 🔬 Gestão de Exames | Configura os limites de alerta por indicador |
        | 🤖 Lançar Resultado / IA | Insere dados clínicos e obtém predição de risco |
        """)

    elif pagina == "pacientes":
        tela_pacientes()

    elif pagina == "config_exames":
        tela_config_exames()

    elif pagina == "ia":
        tela_ia()


if __name__ == "__main__":
    main()
