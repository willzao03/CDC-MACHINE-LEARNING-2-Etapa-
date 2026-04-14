"""
BLOCO 2 + 3 + 4 - PIPELINE COMPLETO DE MACHINE LEARNING
Projeto: Sistema de Predição de Risco Clínico - Biomedicina
Inclui: treinamento, avaliação, visualização e predição de novo paciente
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, ConfusionMatrixDisplay,
                             roc_curve, auc)
from sklearn.preprocessing import label_binarize

# ─────────────────────────────────────────────
# 1. LEITURA DO DATASET
# ─────────────────────────────────────────────
df = pd.read_csv('pacientes.csv')

print("=" * 55)
print("SISTEMA DE PREDIÇÃO DE RISCO CLÍNICO - BIOMEDICINA")
print("=" * 55)
print(f"\nDataset carregado: {df.shape[0]} registros, {df.shape[1]} colunas")
print("\nDistribuição das classes:")
print(df['risco'].value_counts().sort_index()
      .rename({0: 'Baixo (0)', 1: 'Médio (1)', 2: 'Alto (2)'}))

# ─────────────────────────────────────────────
# 2. SEPARAÇÃO DE FEATURES (X) E TARGET (y)
# ─────────────────────────────────────────────
# Removemos a coluna 'nome' pois é texto não relevante para o modelo
X = df[['idade', 'glicose', 'pressao', 'imc', 'colesterol']]
y = df['risco']

# ─────────────────────────────────────────────
# 3. DIVISÃO TREINO / TESTE (80% / 20%)
# ─────────────────────────────────────────────
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\nTreino: {X_train.shape[0]} amostras | Teste: {X_test.shape[0]} amostras")

# ─────────────────────────────────────────────
# 4. NORMALIZAÇÃO DOS DADOS (StandardScaler)
# ─────────────────────────────────────────────
scaler = StandardScaler()
X_train_sc = scaler.fit_transform(X_train)   # aprende a escala no treino
X_test_sc  = scaler.transform(X_test)        # aplica a mesma escala no teste

# ─────────────────────────────────────────────
# 5. DEFINIÇÃO DOS MODELOS
# ─────────────────────────────────────────────
modelos = {
    'Regressão Logística': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest':       RandomForestClassifier(n_estimators=100, random_state=42),
    'KNN':                 KNeighborsClassifier(n_neighbors=5)
}

# ─────────────────────────────────────────────
# 6. TREINAMENTO E AVALIAÇÃO
# ─────────────────────────────────────────────
resultados = {}

print("\n" + "=" * 55)
print("RESULTADOS POR MODELO")
print("=" * 55)

for nome, modelo in modelos.items():
    # Treina o modelo
    modelo.fit(X_train_sc, y_train)

    # Predições no conjunto de teste
    y_pred = modelo.predict(X_test_sc)

    # Métricas
    acc  = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    rec  = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1   = f1_score(y_test, y_pred, average='weighted', zero_division=0)

    # Validação cruzada (k=5) no conjunto de treino
    cv_scores = cross_val_score(modelo, X_train_sc, y_train, cv=5, scoring='accuracy')

    resultados[nome] = {
        'modelo':    modelo,
        'acuracia':  acc,
        'precisao':  prec,
        'recall':    rec,
        'f1':        f1,
        'cv_media':  cv_scores.mean(),
        'cv_std':    cv_scores.std(),
        'y_pred':    y_pred
    }

    print(f"\n{nome}")
    print(f"  Acurácia:          {acc:.4f}")
    print(f"  Precisão:          {prec:.4f}")
    print(f"  Recall:            {rec:.4f}")
    print(f"  F1-Score:          {f1:.4f}")
    print(f"  CV (5-fold) média: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

# ─────────────────────────────────────────────
# 7. MELHOR MODELO
# ─────────────────────────────────────────────
melhor_nome = max(resultados, key=lambda k: resultados[k]['acuracia'])
melhor      = resultados[melhor_nome]

print("\n" + "=" * 55)
print(f"MELHOR MODELO: {melhor_nome}  (Acurácia: {melhor['acuracia']:.4f})")
print("=" * 55)

# ─────────────────────────────────────────────
# 8. VISUALIZAÇÕES
# ─────────────────────────────────────────────

# --- 8.1 Gráfico comparando acurácia dos modelos ---
nomes_mod  = list(resultados.keys())
acuracias  = [resultados[n]['acuracia'] for n in nomes_mod]
cores      = ['#4C72B0', '#55A868', '#C44E52']

fig, ax = plt.subplots(figsize=(8, 5))
barras = ax.bar(nomes_mod, acuracias, color=cores, edgecolor='black', width=0.5)
ax.set_ylim(0, 1.1)
ax.set_ylabel('Acurácia', fontsize=12)
ax.set_title('Comparação de Acurácia entre Modelos', fontsize=14, fontweight='bold')

# Adiciona o valor em cima de cada barra
for barra, val in zip(barras, acuracias):
    ax.text(barra.get_x() + barra.get_width() / 2,
            val + 0.02, f'{val:.4f}', ha='center', va='bottom', fontsize=11)

plt.tight_layout()
plt.savefig('comparacao_modelos.png', dpi=150)
plt.show()
print("\nGráfico salvo: comparacao_modelos.png")

# --- 8.2 Matriz de Confusão do melhor modelo ---
cm = confusion_matrix(y_test, melhor['y_pred'])
disp = ConfusionMatrixDisplay(confusion_matrix=cm,
                               display_labels=['Baixo (0)', 'Médio (1)', 'Alto (2)'])

fig, ax = plt.subplots(figsize=(7, 6))
disp.plot(ax=ax, colorbar=True, cmap='Blues')
ax.set_title(f'Matriz de Confusão - {melhor_nome}', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('matriz_confusao.png', dpi=150)
plt.show()
print("Gráfico salvo: matriz_confusao.png")

# --- 8.3 Curva ROC (opcional, multiclasse - One vs Rest) ---
classes   = [0, 1, 2]
y_test_bin = label_binarize(y_test, classes=classes)
y_prob     = melhor['modelo'].predict_proba(X_test_sc)

fig, ax = plt.subplots(figsize=(8, 6))
cores_roc = ['blue', 'orange', 'green']
labels_roc = ['Baixo Risco', 'Médio Risco', 'Alto Risco']

for i, (cor, label) in enumerate(zip(cores_roc, labels_roc)):
    fpr, tpr, _ = roc_curve(y_test_bin[:, i], y_prob[:, i])
    area = auc(fpr, tpr)
    ax.plot(fpr, tpr, color=cor, lw=2, label=f'{label} (AUC = {area:.2f})')

ax.plot([0, 1], [0, 1], 'k--', lw=1)
ax.set_xlabel('Taxa de Falsos Positivos', fontsize=12)
ax.set_ylabel('Taxa de Verdadeiros Positivos', fontsize=12)
ax.set_title(f'Curva ROC - {melhor_nome}', fontsize=13, fontweight='bold')
ax.legend(loc='lower right')
plt.tight_layout()
plt.savefig('curva_roc.png', dpi=150)
plt.show()
print("Gráfico salvo: curva_roc.png")

# ─────────────────────────────────────────────
# 9. PREDIÇÃO DE NOVO PACIENTE
# ─────────────────────────────────────────────
print("\n" + "=" * 55)
print("PREDIÇÃO - NOVO PACIENTE")
print("=" * 55)

# Dados do novo paciente (altere conforme necessário)
novo_paciente = pd.DataFrame([{
    'idade':      55,
    'glicose':    145.0,
    'pressao':    150.0,
    'imc':        31.5,
    'colesterol': 250.0
}])

print("\nDados do paciente:")
print(novo_paciente.to_string(index=False))

# Normaliza com o mesmo scaler treinado
novo_sc = scaler.transform(novo_paciente)

# Predição
classe_pred  = melhor['modelo'].predict(novo_sc)[0]
probabilidades = melhor['modelo'].predict_proba(novo_sc)[0]

mapa_risco = {0: 'BAIXO RISCO', 1: 'MÉDIO RISCO', 2: 'ALTO RISCO'}
resultado  = mapa_risco[classe_pred]

print(f"\nModelo utilizado: {melhor_nome}")
print(f"\nProbabilidades:")
print(f"  Baixo Risco (0): {probabilidades[0]*100:.1f}%")
print(f"  Médio Risco (1): {probabilidades[1]*100:.1f}%")
print(f"  Alto  Risco (2): {probabilidades[2]*100:.1f}%")
print(f"\n>>> CLASSIFICAÇÃO FINAL: {resultado} <<<")
print("=" * 55)
