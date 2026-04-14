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
| `ml_api.txt` | Passo a passo para expor o modelo via FastAPI + ngrok |
| `prompt_biomedicina.txt` | Prompt utilizado no Claude.ai para geração do projeto |
| `skill_claude.txt` | Skill configurada no Claude.ai |
| `Roteiro_Aula08` | Roteiro completo da aula |

### Tecnologias

- Python 3.x
- pandas, numpy
- scikit-learn
- matplotlib
- FastAPI, uvicorn, pyngrok (para API)

### Como Executar

```bash
# 1. Gerar o dataset
python gerador_dataset.py

# 2. Rodar o pipeline de ML
python pipeline_ml.py
```

Ou abra `biomedicina_colab.ipynb` diretamente no Google Colab.

---

**Curso:** CDC Machine Learning  
**Sprint:** AC-3 - 2ª Etapa (valor: 0,3 ponto)  
**Data:** 13/04/2026
