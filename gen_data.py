import os
os.makedirs("runbooks", exist_ok=True)
rb = {
"high_cpu.txt": "High CPU runbook. Symptoms: CPU utilization spike above normal baseline. Steps: 1) Check top processes. 2) Identify runaway job. 3) Scale out replicas. 4) If CPU stays high for 10 minutes, restart the service (requires human approval).",
"memory_leak.txt": "Memory leak runbook. Symptoms: memory steadily above 85 percent. Steps: 1) Capture heap dump. 2) Check recent deployments. 3) Roll back last release if leak confirmed. 4) Restart service after approval.",
"high_latency.txt": "High latency runbook. Symptoms: latency above 400 ms. Steps: 1) Check database slow queries. 2) Check downstream API health. 3) Enable cache. 4) Escalate to on-call engineer if unresolved in 15 minutes.",
"error_spike.txt": "Error rate spike runbook. Symptoms: error rate above 5 percent. Steps: 1) Check recent deploys. 2) Inspect application logs for stack traces. 3) Roll back if errors began after deploy. 4) Create a P1 ticket.",
}
for k, v in rb.items():
    open(f"runbooks/{k}", "w").write(v)
print("runbooks created")