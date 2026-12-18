"""
Model Evaluation with Pipelines and Cross-Validation
====================================================
Compare models fairly: put preprocessing inside a Pipeline so it is fit
only on training folds, score with stratified k-fold cross-validation, and
tune hyperparameters with a grid search.

Concepts covered:
- Pipeline (scaling + model) to avoid data leakage
- StratifiedKFold cross-validation with several metrics
- GridSearchCV for hyperparameter tuning
- Final check on a held-out test set
"""

from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    cross_validate,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

if __name__ == "__main__":
    X, y = load_breast_cancer(return_X_y=True)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, stratify=y, random_state=42
    )
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    candidates = {
        "logistic_regression": Pipeline([
            ("scale", StandardScaler()),
            ("model", LogisticRegression(max_iter=1000)),
        ]),
        "random_forest": Pipeline([
            ("model", RandomForestClassifier(random_state=42)),
        ]),
    }

    print("Cross-validation on the training set")
    for name, pipeline in candidates.items():
        scores = cross_validate(pipeline, X_train, y_train, cv=cv,
                                scoring=["accuracy", "f1", "roc_auc"])
        print(f"  {name:20s} acc={scores['test_accuracy'].mean():.3f} "
              f"f1={scores['test_f1'].mean():.3f} auc={scores['test_roc_auc'].mean():.3f}")

    search = GridSearchCV(
        candidates["logistic_regression"],
        param_grid={"model__C": [0.01, 0.1, 1, 10]},
        cv=cv,
        scoring="f1",
    )
    search.fit(X_train, y_train)
    print(f"\nBest C: {search.best_params_['model__C']} (cv f1 {search.best_score_:.3f})")

    print("\nHeld-out test set")
    print(classification_report(y_test, search.predict(X_test)))
