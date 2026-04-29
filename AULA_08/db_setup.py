"""
db_setup.py
Projeto: Sistema de Diagnóstico Clínico - Biomedicina
FASE 3 - Passo 1: Criação do Banco de Dados SQLite e migração do CSV

Cria o banco 'clinica.db' com as tabelas:
  - usuarios  : login (user, password)
  - pacientes : cadastro básico (id, nome, idade)
  - exames    : registros clínicos + resultado da IA
  - config_exames: limites de alerta por tipo de exame

Importa os dados do pacientes.csv para a tabela pacientes.
"""

import sqlite3
import pandas as pd
import bcrypt
import os

DB_PATH  = "clinica.db"
CSV_PATH = "pacientes.csv"

# ─────────────────────────────────────────────
# 1. CONEXÃO / CRIAÇÃO DO BANCO
# ─────────────────────────────────────────────
conn = sqlite3.connect(DB_PATH)
cur  = conn.cursor()

# ─────────────────────────────────────────────
# 2. CRIAÇÃO DAS TABELAS
# ─────────────────────────────────────────────

# Tabela de usuários (login)
cur.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    user     TEXT    NOT NULL UNIQUE,
    password TEXT    NOT NULL
)
""")

# Tabela de pacientes
cur.execute("""
CREATE TABLE IF NOT EXISTS pacientes (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,
    nome  TEXT    NOT NULL,
    idade INTEGER NOT NULL
)
""")

# Tabela de exames (histórico clínico + resultado IA)
cur.execute("""
CREATE TABLE IF NOT EXISTS exames (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    id_paciente INTEGER NOT NULL,
    glicose     REAL,
    pressao     REAL,
    imc         REAL,
    colesterol  REAL,
    resultado_ia TEXT,
    data_exame  TEXT DEFAULT (datetime('now','localtime')),
    FOREIGN KEY (id_paciente) REFERENCES pacientes(id)
)
""")

# Tabela de configuração de limites de alerta por exame
cur.execute("""
CREATE TABLE IF NOT EXISTS config_exames (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_exame   TEXT NOT NULL UNIQUE,
    limite_alerta REAL NOT NULL,
    unidade      TEXT
)
""")

conn.commit()
print("Tabelas criadas com sucesso.")

# ─────────────────────────────────────────────
# 3. USUÁRIO ADMIN PADRÃO
# ─────────────────────────────────────────────
# Cria um usuário admin se ainda não existir
admin_user = "admin"
admin_pass = "admin123"

cur.execute("SELECT id FROM usuarios WHERE user = ?", (admin_user,))
if cur.fetchone() is None:
    hashed = bcrypt.hashpw(admin_pass.encode(), bcrypt.gensalt()).decode()
    cur.execute("INSERT INTO usuarios (user, password) VALUES (?, ?)", (admin_user, hashed))
    conn.commit()
    print(f"Usuário padrão criado → user: {admin_user} | senha: {admin_pass}")
else:
    print("Usuário admin já existe.")

# ─────────────────────────────────────────────
# 4. CONFIGURAÇÃO PADRÃO DE EXAMES
# ─────────────────────────────────────────────
config_padrao = [
    ("Glicose",    126.0, "mg/dL"),
    ("Pressão",    140.0, "mmHg"),
    ("IMC",         30.0, "kg/m²"),
    ("Colesterol", 240.0, "mg/dL"),
]

for tipo, limite, unidade in config_padrao:
    cur.execute("""
        INSERT OR IGNORE INTO config_exames (tipo_exame, limite_alerta, unidade)
        VALUES (?, ?, ?)
    """, (tipo, limite, unidade))

conn.commit()
print("Configuração padrão de exames inserida.")

# ─────────────────────────────────────────────
# 5. MIGRAÇÃO DO CSV → TABELA pacientes
# ─────────────────────────────────────────────
if os.path.exists(CSV_PATH):
    df = pd.read_csv(CSV_PATH)

    # Verifica se já foi importado
    cur.execute("SELECT COUNT(*) FROM pacientes")
    total = cur.fetchone()[0]

    if total == 0:
        # Insere apenas nome e idade (dados básicos)
        pacientes_df = df[["nome", "idade"]].drop_duplicates(subset="nome")
        pacientes_df.to_sql("pacientes", conn, if_exists="append", index=False)
        conn.commit()
        print(f"{len(pacientes_df)} pacientes importados do CSV.")
    else:
        print(f"Tabela pacientes já contém {total} registros. Importação ignorada.")
else:
    print(f"Arquivo {CSV_PATH} não encontrado. Rode gerador_dataset.py primeiro.")

conn.close()
print(f"\nBanco de dados '{DB_PATH}' pronto para uso.")
