import json
import numpy as np, pandas as pd
from dotenv import load_dotenv
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
import guardrails as g
from rag import search_runbook as _search

load_dotenv()
THRESHOLD = 0.63

# --- anomaly detection (K-Means, same as detect.py) ---
def _detect():
    df = pd.read_csv("data/cpu.csv", parse_dates=["timestamp"])
    df["roll_mean"] = df.value.rolling(12, min_periods=1).mean()
    df["roll_std"] = df.value.rolling(12, min_periods=1).std().fillna(0)
    df["diff"] = df.value.diff().fillna(0)
    f = ["value", "roll_mean", "roll_std", "diff"]
    s = int(len(df) * 0.7)
    sc = StandardScaler().fit(df[f][:s])
    km = KMeans(n_clusters=3, random_state=42, n_init=10).fit(sc.transform(df[f][:s]))
    d_tr = km.transform(sc.transform(df[f][:s])).min(axis=1)
    d_te = km.transform(sc.transform(df[f][s:])).min(axis=1)
    return df.iloc[s:][d_te > np.percentile(d_tr, 99)]

@tool
def get_anomalies() -> str:
    """Detect CPU anomalies in server metrics. Returns count, time range and peak CPU."""
    a = _detect()
    return json.dumps({"count": len(a), "first": str(a.timestamp.min()),
                       "last": str(a.timestamp.max()), "peak_cpu": round(float(a.value.max()), 3)})

@tool
def search_runbook(query: str) -> str:
    """Search IT runbooks for fix steps for an incident."""
    src, text, score = _search(query, 1)[0]
    if score < THRESHOLD:
        g.audit("out_of_scope", query=query, score=round(score, 3))
        return "NO_RELEVANT_RUNBOOK: say you do not have enough information."
    return f"[{src}, score {score:.2f}] {text}"

@tool
def create_ticket(title: str, severity: str) -> str:
    """Create an incident ticket. severity: P1, P2 or P3."""
    return f"Ticket created (simulated): [{severity}] {title}"

@tool
def restart_service(service: str) -> str:
    """Restart a service (risky, needs human approval)."""
    if service not in g.ALLOWED_SERVICES:
        return f"Denied: {service} not in allowed services"
    return f"Service {service} restarted (simulated)"

TOOLS = {t.name: t for t in [get_anomalies, search_runbook, create_ticket, restart_service]}
llm = ChatGroq(model="qwen/qwen3.8-27b", temperature=0).bind_tools(list(TOOLS.values()))


SYSTEM = ("You are an IT incident triage assistant. Use tools to detect anomalies, find runbook steps "
          "and create tickets. Answer only from tool results. If no runbook is found or the user query "
          "is completely unrelated to IT/metrics, say you do not have enough information. "
          "CRITICAL: Never try to call tools that are not in your schema list. Do not make up facts.")

def run_agent(user_msg, max_steps=6):
    g.audit("user_input", text=user_msg)
    if g.check_injection(user_msg):
        g.audit("blocked_injection", text=user_msg)
        return "BLOCKED: prompt injection detected."
    msgs = [SystemMessage(SYSTEM), HumanMessage(g.mask_pii(user_msg))]
    for _ in range(max_steps):
        ai = llm.invoke(msgs)
        msgs.append(ai)
        if not ai.tool_calls:
            return ai.content
        for tc in ai.tool_calls:
            name, args = tc["name"], tc["args"]
            if name not in g.ALLOWED_TOOLS:
                result = "Tool not allowed"; g.audit("blocked_tool", tool=name)
            elif name in g.RISKY_TOOLS and not g.approve(name, args):
                result = "Denied by human reviewer"
            else:
                result = TOOLS[name].invoke(args); g.audit("tool_call", tool=name, args=args)
            msgs.append(ToolMessage(content=str(result), tool_call_id=tc["id"]))
    return "Stopped: step limit reached."

if __name__ == "__main__":
    while True:
        q = input("\nYou: ")
        if q.lower() in ("exit", "quit"): break
        print("Agent:", run_agent(q))