"""Agent-assist style triage API: suggests a runbook fix; the engineer decides."""
import os, secrets
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
import guardrails as g
import watson_nlu
from rag import search_runbook

load_dotenv()
THRESHOLD = 0.63
app = FastAPI(title="IncidentIQ Triage API")


class Incident(BaseModel):
    description: str = Field(min_length=5, max_length=1000)


@app.post("/triage")
def triage(incident: Incident, x_api_key: str = Header(default="")):
    expected = os.getenv("TRIAGE_API_KEY", "")
    if not expected or not secrets.compare_digest(x_api_key.encode(), expected.encode()):
        raise HTTPException(401, "Invalid API key")
    if g.check_injection(incident.description):
        g.audit("blocked_injection", source="api")
        return {"status": "blocked", "suggestion": None, "runbook": None, "score": None, "nlu": None}
    text = g.mask_pii(incident.description)  # mask before sending to Watson
    nlu = watson_nlu.analyze(text)
    src, step, score = search_runbook(text, 1)[0]
    found = score >= THRESHOLD
    g.audit("triage", runbook=src if found else None, score=round(score, 3))
    return {"status": "suggested" if found else "no_runbook",
            "suggestion": step if found else None,
            "runbook": src if found else None,
            "score": round(score, 3), "nlu": nlu}
