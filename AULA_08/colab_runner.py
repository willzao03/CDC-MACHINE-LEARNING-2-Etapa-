"""
colab_runner.py
Projeto: Sistema de Diagnóstico Clínico - Biomedicina
FASE 3 - Execução no Google Colab via túnel ngrok

INSTRUÇÕES:
  1. Abra o Google Colab e crie um novo notebook.
  2. Na primeira célula, instale as dependências (Célula 1).
  3. Nas células seguintes, cole cada bloco na ordem indicada.
  4. Aguarde o link público do ngrok aparecer e clique para abrir o sistema.

─────────────────────────────────────────────────────────────────────────────
CÉLULA 1 — Instalar dependências
─────────────────────────────────────────────────────────────────────────────
"""

# Cole na Célula 1 do Colab:
CELULA_1 = """
!pip install streamlit pyngrok bcrypt pandas scikit-learn joblib -q
"""

# ─────────────────────────────────────────────────────────────────────────────
# CÉLULA 2 — Criar os arquivos de código no Colab
# ─────────────────────────────────────────────────────────────────────────────
# Cole na Célula 2 do Colab:
CELULA_2 = """
# Faz o upload dos arquivos do GitHub para o ambiente Colab
import subprocess

# Clone o repositório (substitua pela URL do seu repositório)
subprocess.run([
    "git", "clone",
    "https://github.com/willzao03/CDC-MACHINE-LEARNING-2-Etapa-.git",
    "/content/projeto"
], check=True)

import os
os.chdir("/content/projeto/AULA_08")
print("Diretório atual:", os.getcwd())
"""

# ─────────────────────────────────────────────────────────────────────────────
# CÉLULA 3 — Gerar dataset, treinar modelo e salvar .pkl
# ─────────────────────────────────────────────────────────────────────────────
CELULA_3 = """
import subprocess

# Gera o dataset sintético
subprocess.run(["python", "gerador_dataset.py"], check=True)

# Treina o pipeline de ML
subprocess.run(["python", "pipeline_ml.py"], check=True)

# Salva o melhor modelo como modelo_clinico.pkl
# (adicione ao final do pipeline_ml.py se ainda não estiver lá)
import joblib, pandas as pd, numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

df = pd.read_csv("pacientes.csv")
X  = df[["idade", "glicose", "pressao", "imc", "colesterol"]]
y  = df["risco"]

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)

from sklearn.pipeline import Pipeline
modelo_final = Pipeline([
    ("scaler", StandardScaler()),
    ("clf",    RandomForestClassifier(n_estimators=100, random_state=42))
])
modelo_final.fit(X, y)
joblib.dump(modelo_final, "modelo_clinico.pkl")
print("modelo_clinico.pkl salvo!")
"""

# ─────────────────────────────────────────────────────────────────────────────
# CÉLULA 4 — Criar banco de dados
# ─────────────────────────────────────────────────────────────────────────────
CELULA_4 = """
import subprocess
subprocess.run(["python", "db_setup.py"], check=True)
"""

# ─────────────────────────────────────────────────────────────────────────────
# CÉLULA 5 — Iniciar Streamlit com túnel ngrok
# ─────────────────────────────────────────────────────────────────────────────
CELULA_5 = """
import subprocess, threading, time
from pyngrok import ngrok

# ⚠️  Substitua pelo seu token em: https://dashboard.ngrok.com/get-started/your-authtoken
NGROK_TOKEN = "COLE_SEU_TOKEN_AQUI"
ngrok.set_auth_token(NGROK_TOKEN)

# Inicia o Streamlit em background
proc = subprocess.Popen(
    ["streamlit", "run", "app.py",
     "--server.port", "8501",
     "--server.headless", "true"],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

time.sleep(4)  # aguarda o servidor subir

# Cria o túnel público
tunnel = ngrok.connect(8501)
print("=" * 60)
print(f"  SISTEMA ONLINE: {tunnel.public_url}")
print("  Acesse o link acima no navegador.")
print("=" * 60)
"""

# ─────────────────────────────────────────────────────────────────────────────
# IMPRESSÃO DO GUIA (execute este arquivo localmente para ver as instruções)
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    guia = f"""
╔══════════════════════════════════════════════════════════════╗
║        GUIA DE EXECUÇÃO NO GOOGLE COLAB                      ║
╠══════════════════════════════════════════════════════════════╣
║  Cole cada bloco abaixo em uma célula separada do Colab.     ║
╚══════════════════════════════════════════════════════════════╝

── CÉLULA 1 ── Instalar dependências ──────────────────────────
{CELULA_1}

── CÉLULA 2 ── Clonar repositório ─────────────────────────────
{CELULA_2}

── CÉLULA 3 ── Gerar dataset e treinar modelo ─────────────────
{CELULA_3}

── CÉLULA 4 ── Criar banco de dados ───────────────────────────
{CELULA_4}

── CÉLULA 5 ── Iniciar Streamlit + ngrok ──────────────────────
{CELULA_5}
"""
    print(guia)
