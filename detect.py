import json
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_score, recall_score, f1_score

np.random.seed(42)
df = pd.read_csv("data/cpu.csv", parse_dates=["timestamp"])
windows = json.load(open("data/windows.json"))

# ground-truth labels from NAB windows
df["label"] = 0
for s, e in windows:
    m = (df.timestamp >= pd.to_datetime(s)) & (df.timestamp <= pd.to_datetime(e))
    df.loc[m, "label"] = 1

# features
df["roll_mean"] = df.value.rolling(12, min_periods=1).mean()
df["roll_std"] = df.value.rolling(12, min_periods=1).std().fillna(0)
df["diff"] = df.value.diff().fillna(0)
feats = ["value", "roll_mean", "roll_std", "diff"]

# time-based split: first 70% train, last 30% test
split = int(len(df) * 0.7)
train, test = df.iloc[:split], df.iloc[split:].copy()
print("train anomalies:", train.label.sum(), "| test anomalies:", test.label.sum())

sc = StandardScaler().fit(train[feats])
Xtr, Xte = sc.transform(train[feats]), sc.transform(test[feats])

preds = {}

# 1) threshold baseline: mean + 3*std (train only)
thr = train.value.mean() + 3 * train.value.std()
preds["Threshold (3-sigma)"] = (test.value > thr).astype(int).values

# 2) Isolation Forest, cutoff = 1st percentile of train scores
iso = IsolationForest(n_estimators=200, random_state=42).fit(Xtr)
cut = np.percentile(iso.decision_function(Xtr), 1)
preds["Isolation Forest"] = (iso.decision_function(Xte) < cut).astype(int)

# 3) K-Means, cutoff = 99th percentile of train distances
km = KMeans(n_clusters=3, random_state=42, n_init=10).fit(Xtr)
d_tr = km.transform(Xtr).min(axis=1)
d_te = km.transform(Xte).min(axis=1)
preds["K-Means"] = (d_te > np.percentile(d_tr, 99)).astype(int)

# evaluation
y = test.label.values
test_windows = [(pd.to_datetime(s), pd.to_datetime(e)) for s, e in windows]
rows = []
for name, p in preds.items():
    hit = 0
    for s, e in test_windows:
        m = ((test.timestamp >= s) & (test.timestamp <= e)).values
        hit += int(p[m].sum() > 0)
    rows.append({
        "Method": name,
        "Precision": round(precision_score(y, p, zero_division=0), 3),
        "Recall": round(recall_score(y, p, zero_division=0), 3),
        "F1": round(f1_score(y, p, zero_division=0), 3),
        "Windows detected": f"{hit}/{len(test_windows)}",
        "Flagged points": int(p.sum()),
    })
res = pd.DataFrame(rows)
print(res.to_string(index=False))
res.to_csv("detection_results.csv", index=False)
# window-level metrics: detection delay + false alarms outside windows
in_any = np.zeros(len(test), dtype=bool)
for s, e in test_windows:
    in_any |= ((test.timestamp >= s) & (test.timestamp <= e)).values

rows2 = []
for name, p in preds.items():
    delays = []
    for s, e in test_windows:
        m = ((test.timestamp >= s) & (test.timestamp <= e)).values
        idx = np.where(p.astype(bool) & m)[0]
        if len(idx):
            delays.append(int((test.timestamp.values[idx[0]] - np.datetime64(s)) / np.timedelta64(1, "m")))
    rows2.append({
        "Method": name,
        "Windows detected": f"{len(delays)}/{len(test_windows)}",
        "Delay per window (min)": delays,
        "False alarms (outside windows)": int((p.astype(bool) & ~in_any).sum()),
    })
res2 = pd.DataFrame(rows2)
print(res2.to_string(index=False))
res2.to_csv("window_results.csv", index=False)