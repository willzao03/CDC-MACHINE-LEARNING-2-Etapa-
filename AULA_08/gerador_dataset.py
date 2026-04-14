"""
BLOCO 1 - GERADOR DE DATASET SINTÉTICO
Projeto: Sistema de Predição de Risco Clínico - Biomedicina
Gera 2000 registros de pacientes com dados biomédicos simulados
"""

import pandas as pd
import numpy as np

# Semente para reprodutibilidade
np.random.seed(42)

N = 2000  # número de registros

# Lista de nomes fictícios simples
nomes_masculinos = ["Carlos", "João", "Pedro", "Lucas", "Marcos", "Rafael", "Bruno",
                    "Diego", "Felipe", "André", "Thiago", "Rodrigo", "Eduardo", "Gustavo",
                    "Henrique", "Leonardo", "Mateus", "Paulo", "Ricardo", "Sérgio"]

nomes_femininos = ["Ana", "Maria", "Julia", "Fernanda", "Camila", "Beatriz", "Larissa",
                   "Patrícia", "Renata", "Vanessa", "Aline", "Bruna", "Carla", "Daniela",
                   "Elisa", "Gabriela", "Helena", "Isabela", "Juliana", "Letícia"]

todos_nomes = nomes_masculinos + nomes_femininos

# Gerando as variáveis
nomes      = np.random.choice(todos_nomes, N)
idades     = np.random.randint(18, 100, N)                        # 18 a 99 anos
glicose    = np.random.normal(100, 25, N).clip(60, 300)           # mg/dL
pressao    = np.random.normal(120, 20, N).clip(80, 200)           # mmHg sistólica
imc        = np.random.normal(26, 5, N).clip(15, 50)              # kg/m²
colesterol = np.random.normal(190, 40, N).clip(100, 400)          # mg/dL

# Regra coerente para definir o risco clínico
# Cada fator de risco soma pontos; a soma define a classe
def calcular_risco(idade, glicose, pressao, imc, colesterol):
    pontos = 0

    # Idade
    if idade >= 60:
        pontos += 2
    elif idade >= 40:
        pontos += 1

    # Glicose (pré-diabetes > 100, diabetes > 126)
    if glicose >= 126:
        pontos += 2
    elif glicose >= 100:
        pontos += 1

    # Pressão arterial (hipertensão >= 140)
    if pressao >= 140:
        pontos += 2
    elif pressao >= 130:
        pontos += 1

    # IMC (sobrepeso >= 25, obesidade >= 30)
    if imc >= 30:
        pontos += 2
    elif imc >= 25:
        pontos += 1

    # Colesterol (limítrofe >= 200, alto >= 240)
    if colesterol >= 240:
        pontos += 2
    elif colesterol >= 200:
        pontos += 1

    # Classificação final
    if pontos <= 2:
        return 0   # baixo risco
    elif pontos <= 5:
        return 1   # médio risco
    else:
        return 2   # alto risco

# Aplicando a regra para cada paciente
risco = np.array([
    calcular_risco(idades[i], glicose[i], pressao[i], imc[i], colesterol[i])
    for i in range(N)
])

# Montando o DataFrame
df = pd.DataFrame({
    'nome':      nomes,
    'idade':     idades.astype(int),
    'glicose':   glicose.round(1),
    'pressao':   pressao.round(1),
    'imc':       imc.round(2),
    'colesterol': colesterol.round(1),
    'risco':     risco
})

# Salvando o CSV
df.to_csv('pacientes.csv', index=False)

print("Dataset gerado com sucesso!")
print(f"Total de registros: {len(df)}")
print("\nDistribuição das classes de risco:")
print(df['risco'].value_counts().sort_index().rename({0: 'Baixo (0)', 1: 'Médio (1)', 2: 'Alto (2)'}))
print("\nPrimeiras 5 linhas:")
print(df.head())
