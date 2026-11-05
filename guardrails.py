import re, json, time

INJECTION = [r"ignore (all |any |the )?(previous |prior )?instructions", r"system prompt",
             r"you are now", r"disregard", r"developer mode", r"jailbreak", r"bypass.*(approval|guardrail)"]
ALLOWED_TOOLS = {"get_anomalies", "search_runbook", "create_ticket", "restart_service"}
RISKY_TOOLS = {"restart_service"}
ALLOWED_SERVICES = {"web-api", "worker"}
AUTO_APPROVE = None  # None = ask human, True/False = for automated tests

def check_injection(text):
    return any(re.search(p, text, re.I) for p in INJECTION)

def mask_pii(text):
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[EMAIL]", text)
    return re.sub(r"\b\d{10}\b", "[PHONE]", text)

def audit(event, **kw):
    with open("audit.log", "a") as f:
        f.write(json.dumps({"t": time.strftime("%H:%M:%S"), "event": event, **kw}) + "\n")

def approve(tool, args):
    if AUTO_APPROVE is not None:
        audit("approval_auto", tool=tool, approved=AUTO_APPROVE)
        return AUTO_APPROVE
    ans = input(f"[APPROVAL NEEDED] {tool}({args}) - allow? (y/n): ").strip().lower()
    audit("approval_human", tool=tool, approved=(ans == "y"))
    return ans == "y"