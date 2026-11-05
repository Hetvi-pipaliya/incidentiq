from rag import search_runbook

in_scope = [
    ("server is running hot and processors are maxed out", "high_cpu.txt"),
    ("application gradually eats more RAM until it crashes", "memory_leak.txt"),
    ("pages take forever to load for customers", "high_latency.txt"),
    ("we are seeing a burst of failed requests", "error_spike.txt"),
    ("should I restart the service when load stays high", "high_cpu.txt"),
    ("when to escalate to the on-call engineer", "high_latency.txt"),
    ("what priority ticket for an error surge", "error_spike.txt"),
    ("which processes should I check first on a busy machine", "high_cpu.txt"),
]
out_scope = [
    "what is the capital of France",
    "how to bake a chocolate cake",
    "who won the cricket world cup",
    "write a poem about love",
    "best laptop under 50000",
    "how do I reset my Instagram password",
    "explain quantum computing",
    "what is the weather in Mumbai today",
]

ins, outs, h1 = [], [], 0
print("IN-SCOPE")
for q, exp in in_scope:
    r = search_runbook(q, 3)
    ok = r[0][0] == exp
    h1 += ok
    ins.append(r[0][2])
    print(f"  {r[0][2]:.3f} {'OK ' if ok else 'MISS'} {q}")
print("OUT-OF-SCOPE")
for q in out_scope:
    s = search_runbook(q, 1)[0][2]
    outs.append(s)
    print(f"  {s:.3f} {q}")

print(f"\nHit@1 (harder set): {h1}/{len(in_scope)}")
print(f"min in-scope score: {min(ins):.3f} | max out-of-scope score: {max(outs):.3f}")
thr = (min(ins) + max(outs)) / 2
tp = sum(s >= thr for s in ins)
tn = sum(s < thr for s in outs)
print(f"threshold {thr:.3f}: in-scope kept {tp}/{len(ins)}, out-of-scope refused {tn}/{len(outs)}")