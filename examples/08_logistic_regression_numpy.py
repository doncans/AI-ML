"""
Logistic Regression from Scratch
================================
Train a binary classifier with gradient descent using only NumPy, to see
what libraries like scikit-learn do under the hood.

Concepts covered:
- Sigmoid and binary cross-entropy loss
- Batch gradient descent with L2 regularization
- Feature standardization
- Accuracy, precision and recall
"""

import numpy as np


def make_data(n=400, seed=0):
    rng = np.random.default_rng(seed)
    X0 = rng.normal(loc=[-1.5, -1.0], scale=1.0, size=(n // 2, 2))
    X1 = rng.normal(loc=[1.5, 1.0], scale=1.0, size=(n // 2, 2))
    X = np.vstack([X0, X1])
    y = np.concatenate([np.zeros(n // 2), np.ones(n // 2)])
    order = rng.permutation(n)
    return X[order], y[order]


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


class LogisticRegression:
    def __init__(self, lr=0.1, epochs=500, l2=0.01):
        self.lr, self.epochs, self.l2 = lr, epochs, l2

    def fit(self, X, y):
        self.mean_, self.std_ = X.mean(axis=0), X.std(axis=0) + 1e-12
        Xs = (X - self.mean_) / self.std_
        self.w = np.zeros(X.shape[1])
        self.b = 0.0
        self.losses = []
        for _ in range(self.epochs):
            p = sigmoid(Xs @ self.w + self.b)
            error = p - y
            self.w -= self.lr * (Xs.T @ error / len(y) + self.l2 * self.w)
            self.b -= self.lr * error.mean()
            eps = 1e-12
            loss = -np.mean(y * np.log(p + eps) + (1 - y) * np.log(1 - p + eps))
            self.losses.append(loss)
        return self

    def predict_proba(self, X):
        return sigmoid(((X - self.mean_) / self.std_) @ self.w + self.b)

    def predict(self, X, threshold=0.5):
        return (self.predict_proba(X) >= threshold).astype(int)


def metrics(y_true, y_pred):
    tp = int(np.sum((y_pred == 1) & (y_true == 1)))
    fp = int(np.sum((y_pred == 1) & (y_true == 0)))
    fn = int(np.sum((y_pred == 0) & (y_true == 1)))
    return {
        "accuracy": float(np.mean(y_pred == y_true)),
        "precision": tp / (tp + fp) if tp + fp else 0.0,
        "recall": tp / (tp + fn) if tp + fn else 0.0,
    }


if __name__ == "__main__":
    X, y = make_data()
    split = int(0.8 * len(y))
    model = LogisticRegression().fit(X[:split], y[:split])
    print(f"loss: {model.losses[0]:.3f} -> {model.losses[-1]:.3f}")
    print(metrics(y[split:], model.predict(X[split:])))
