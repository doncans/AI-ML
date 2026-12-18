"""
Retrieval for RAG (Retrieval-Augmented Generation)
==================================================
Find the most relevant document chunks for a question and build a grounded
prompt from them. The vectors here are TF-IDF built with NumPy, so the
example runs without a model; in production the same flow uses an
embedding model and a vector database.

Concepts covered:
- Chunking documents
- TF-IDF vectors and cosine similarity
- Top-k retrieval with a score threshold
- Building a prompt that cites its sources
"""

import math
import re
from collections import Counter

import numpy as np

DOCUMENTS = {
    "onboarding.md": (
        "New engineers get laptop access on day one. "
        "Production access needs a manager approval and a completed security course."
    ),
    "oncall.md": (
        "The on-call engineer acknowledges pages within 15 minutes. "
        "Incidents are reviewed in a blameless postmortem within five working days."
    ),
    "deploy.md": (
        "Deployments run through CI. A release needs green tests and one code review. "
        "Rollbacks use the previous container image tag."
    ),
}


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def chunk(text, max_words=20):
    """Split text into sentence-based chunks of at most `max_words` words."""
    chunks, current = [], []
    for sentence in re.split(r"(?<=[.!?])\s+", text.strip()):
        words = sentence.split()
        if current and len(current) + len(words) > max_words:
            chunks.append(" ".join(current))
            current = []
        current.extend(words)
    if current:
        chunks.append(" ".join(current))
    return chunks


class TfidfIndex:
    def __init__(self, chunks):
        self.chunks = chunks  # list of (source, text)
        tokens = [tokenize(text) for _, text in chunks]
        self.vocab = {word: i for i, word in enumerate(sorted({w for t in tokens for w in t}))}
        doc_freq = Counter(word for t in tokens for word in set(t))
        n = len(chunks)
        self.idf = np.zeros(len(self.vocab))
        for word, i in self.vocab.items():
            self.idf[i] = math.log((1 + n) / (1 + doc_freq[word])) + 1
        self.matrix = np.vstack([self._vector(t) for t in tokens])

    def _vector(self, tokens):
        vec = np.zeros(len(self.vocab))
        for word, count in Counter(tokens).items():
            if word in self.vocab:
                vec[self.vocab[word]] = count
        vec *= self.idf
        norm = np.linalg.norm(vec)
        return vec / norm if norm else vec

    def search(self, query, k=2, min_score=0.05):
        scores = self.matrix @ self._vector(tokenize(query))
        ranked = np.argsort(scores)[::-1][:k]
        return [(self.chunks[i][0], self.chunks[i][1], float(scores[i]))
                for i in ranked if scores[i] >= min_score]


def build_index(documents):
    return TfidfIndex([(source, piece) for source, text in documents.items()
                       for piece in chunk(text)])


def build_prompt(question, hits):
    if not hits:
        context = "No relevant documents were found."
    else:
        context = "\n".join(f"[{source}] {text}" for source, text, _ in hits)
    return (
        "Answer the question using only the context below. "
        "Cite the source in brackets. If the answer is not in the context, say so.\n\n"
        f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    )


if __name__ == "__main__":
    index = build_index(DOCUMENTS)
    question = "How fast must on-call respond to a page?"
    hits = index.search(question)
    for source, text, score in hits:
        print(f"{score:.3f}  {source}: {text}")
    print()
    print(build_prompt(question, hits))
