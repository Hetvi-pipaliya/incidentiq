import os, re
import numpy as np
from fastembed import TextEmbedding

model = TextEmbedding("BAAI/bge-small-en-v1.5")

def _norm(v):
    v = np.array(v)
    return v / np.linalg.norm(v)

def load_chunks(folder="runbooks"):
    chunks = []
    for fn in sorted(os.listdir(folder)):
        text = open(os.path.join(folder, fn)).read()
        title = text.split(".")[0]
        parts = re.split(r"\s(?=\d\) )", text)
        for i, p in enumerate(parts):
            chunks.append({"source": fn, "text": p if i == 0 else f"{title}. {p}"})
    return chunks

chunks = load_chunks()
emb = np.array([_norm(e) for e in model.embed([c["text"] for c in chunks])])

def search_runbook(query, k=3):
    q = _norm(list(model.embed([query]))[0])
    scores = emb @ q
    top = np.argsort(scores)[::-1][:k]
    return [(chunks[i]["source"], chunks[i]["text"], float(scores[i])) for i in top]

if __name__ == "__main__":
    tests = [
        ("CPU usage is very high on the server", "high_cpu.txt"),
        ("a process is consuming all processor capacity", "high_cpu.txt"),
        ("how to handle a CPU spike", "high_cpu.txt"),
        ("memory keeps growing and never gets released", "memory_leak.txt"),
        ("RAM usage above 85 percent after deployment", "memory_leak.txt"),
        ("how to take a heap dump", "memory_leak.txt"),
        ("API responses are very slow", "high_latency.txt"),
        ("database queries taking too long", "high_latency.txt"),
        ("response time above 400 ms", "high_latency.txt"),
        ("sudden increase in 5xx errors", "error_spike.txt"),
        ("errors started right after a release", "error_spike.txt"),
        ("when should a P1 ticket be created", "error_spike.txt"),
    ]
    h1 = h3 = 0
    for q, exp in tests:
        srcs = [r[0] for r in search_runbook(q, 3)]
        h1 += srcs[0] == exp
        h3 += exp in srcs
    print(f"Chunks: {len(chunks)} | Queries: {len(tests)}")
    print(f"Hit@1: {h1}/{len(tests)} = {h1/len(tests):.2f}")
    print(f"Hit@3: {h3}/{len(tests)} = {h3/len(tests):.2f}")