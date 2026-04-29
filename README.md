# CDC Machine Learning - 2ª Etapa

Projeto acadêmico desenvolvido na disciplina de Machine Learning, focado em predição de risco clínico aplicada à Biomedicina.

## Aula 08 - Sistema de Predição de Risco Clínico

### Descrição

Sistema de ML que prediz o nível de risco clínico de pacientes com base em dados biomédicos sintéticos. O projeto cobre o ciclo completo: geração de dados, treinamento de modelos, avaliação e exposição via API.

### Dataset

- 2000 registros sintéticos gerados com `gerador_dataset.py`
- Variáveis: `nome`, `idade`, `glicose`, `pressao`, `imc`, `colesterol`
- Target: `risco` (0 = baixo, 1 = médio, 2 = alto)

### Modelos Treinados

- Regressão Logística
- Random Forest
- KNN (K-Nearest Neighbors)

### Avaliação

- Acurácia, Precisão, Recall, F1-Score
- Validação cruzada k-fold (k=5)
- Matriz de Confusão
- Curva ROC (multiclasse - One vs Rest)

### Arquivos

| Arquivo | Descrição |
|---|---|
| `gerador_dataset.py` | Gera o dataset sintético de pacientes |
| `pipeline_ml.py` | Pipeline completo de ML (treino, avaliação, visualização) |
| `pacientes.csv` | Dataset gerado com 2000 registros |
| `biomedicina_colab.ipynb` | Notebook para execução no Google Colab |
| `db_setup.py` | Cria o banco SQLite `clinica.db` e importa o CSV |
| `app.py` | Interface Streamlit completa (login, pacientes, exames, IA) |
| `colab_runner.py` | Guia passo a passo para rodar no Google Colab via ngrok |
| `ml_api.txt` | Passo a passo para expor o modelo via FastAPI + ngrok |
| `prompt_biomedicina.txt` | Prompt utilizado no Claude.ai para geração do projeto |
| `skill_claude.txt` | Skill configurada no Claude.ai |
| `Roteiro_Aula08` | Roteiro completo da aula |

---

## FASE 3 — Integração: Banco de Dados + IA + Interface

### Stack Tecnológica

| Camada | Tecnologia |
|---|---|
| Linguagem | Python 3.10+ |
| Interface (Front-end) | Streamlit (via túnel ngrok no Google Colab) |
| Banco de Dados | SQLite3 (persistência local e relacional) |
| Machine Learning | Scikit-Learn (Random Forest / Regressão Logística / KNN) |
| Persistência do Modelo | Joblib (.pkl) |
| Autenticação | bcrypt |

### Estrutura do Banco de Dados (`clinica.db`)

- **usuarios** — login (user, password com hash bcrypt)
- **pacientes** — cadastro básico (id, nome, idade)
- **exames** — histórico clínico + resultado da IA (glicose, pressao, imc, colesterol, resultado_ia)
- **config_exames** — limites de alerta configuráveis por tipo de exame

### Fluxo de Funcionamento

1. **Geração** — `gerador_dataset.py` cria `pacientes.csv` com 2000 registros sintéticos
2. **Treinamento** — `pipeline_ml.py` treina os modelos e salva `modelo_clinico.pkl`
3. **Migração** — `db_setup.py` cria o banco e importa os dados do CSV
4. **Interface** — `app.py` (Streamlit) conecta tudo: login → cadastro → exames → predição IA

### Como Executar Localmente

```bash
# 1. Instalar dependências
pip install streamlit pandas scikit-learn joblib bcrypt

# 2. Gerar dataset e treinar modelo
python gerador_dataset.py
python pipeline_ml.py

# 3. Criar banco de dados
python db_setup.py

# 4. Iniciar a interface
streamlit run app.py
```

### Como Executar no Google Colab

Siga as instruções do arquivo `colab_runner.py` — ele contém 5 células prontas para colar no Colab, incluindo o túnel ngrok para acesso público.

---

**Curso:** CDC Machine Learning  
**Sprint:** AC-3 - 2ª Etapa (valor: 0,3 ponto)  
**Data:** 13/04/2026
