# AI-ML

A hands-on collection of AI/ML examples for learning core machine learning concepts with Python and scikit-learn.

## Examples

| # | Topic | File | Concepts |
|---|-------|------|----------|
| 1 | **Linear Regression** | `examples/01_linear_regression.py` | Regression, train/test split, MSE, R² score, residual analysis |
| 2 | **Classification** | `examples/02_classification.py` | Decision Trees, Random Forest, KNN, confusion matrix, feature importance |
| 3 | **Clustering** | `examples/03_clustering.py` | K-Means, elbow method, feature scaling, unsupervised learning |
| 4 | **Neural Network** | `examples/04_neural_network.py` | MLP classifier, digit recognition, training curves, confidence analysis |
| 5 | **RAG Retrieval** | `examples/05_rag_retrieval.py` | Chunking, TF-IDF vectors, cosine similarity, top-k retrieval, grounded prompts |
| 6 | **Agent Tool Calling** | `examples/06_agent_tool_calling.py` | Tool registry, JSON tool calls, observation loop, step limit, error handling |
| 7 | **Prompt Templates** | `examples/07_prompt_templates.py` | Versioned templates, few-shot examples, JSON output parsing and validation |
| 8 | **Logistic Regression from Scratch** | `examples/08_logistic_regression_numpy.py` | Sigmoid, cross-entropy, gradient descent, L2, precision and recall |
| 9 | **Model Evaluation** | `examples/09_model_evaluation.py` | Pipelines, stratified k-fold, GridSearchCV, held-out test set |

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run any example
python examples/01_linear_regression.py
python examples/02_classification.py
python examples/03_clustering.py
python examples/04_neural_network.py
python examples/05_rag_retrieval.py
python examples/06_agent_tool_calling.py

# Tests for examples 5 to 8
pip install pytest
pytest tests
```

## What You'll Learn

- **Supervised Learning**: Predicting continuous values (regression) and categories (classification)
- **Unsupervised Learning**: Finding hidden patterns in data without labels (clustering)
- **Neural Networks**: Building multi-layer perceptrons for image recognition
- **LLM Applications**: Retrieval for RAG, agent tool-calling loops, prompt templates and output validation
- **Model Evaluation**: Metrics like accuracy, MSE, R², confusion matrices
- **Data Visualization**: Plotting results with matplotlib and seaborn

## Requirements

- Python 3.9+
- See `requirements.txt` for package dependencies
