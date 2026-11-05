import json

notebook_content = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# IncidentIQ: AI Copilot for IT Incident Triage\n",
    "### Performance Metrics & Evaluation Dashboard"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "import pandas as pd\n",
    "import numpy as np\n",
    "import matplotlib.pyplot as plt\n",
    "import seaborn as sns\n",
    "print(\"Dashboard Libraries Loaded Successfully!\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Anomaly Detection Engine Results"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "detection_data = {\n",
    "    'Method': ['3-Sigma Baseline', 'Isolation Forest', 'K-Means (k=3)'],\n",
    "    'Precision': [0.500, 0.500, 0.809],\n",
    "    'Recall': [0.007, 0.030, 0.095],\n",
    "    'F1-Score': [0.015, 0.056, 0.169],\n",
    "    'Labeled Windows Detected': ['2/2', '2/2', '2/2'],\n",
    "    'Total Flagged Points': [6, 24, 47],\n",
    "    'False Alarms': [3, 12, 12]\n",
    "}\n",
    "df_detect = pd.DataFrame(detection_data)\n",
    "df_detect"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Model Performance Evaluation Chart"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "plt.figure(figsize=(8, 4.5))\n",
    "x = np.arange(len(df_detect['Method']))\n",
    "width = 0.25\n",
    "\n",
    "plt.bar(x - width, df_detect['Precision'], width, label='Precision', color='#4A90E2')\n",
    "plt.bar(x, df_detect['Recall'], width, label='Recall', color='#F5A623')\n",
    "plt.bar(x + width, df_detect['F1-Score'], width, label='F1-Score', color='#7ED321')\n",
    "\n",
    "plt.xlabel('Detection Algorithms')\n",
    "plt.ylabel('Scores')\n",
    "plt.title('IncidentIQ Anomaly Detection Model Comparison')\n",
    "plt.xticks(x, df_detect['Method'])\n",
    "plt.legend()\n",
    "plt.grid(axis='y', linestyle='--', alpha=0.5)\n",
    "plt.tight_layout()\n",
    "plt.show()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. RAG Retrieval & Guardrail System Audit"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": None,
   "metadata": {},
   "outputs": [],
   "source": [
    "rag_data = {\n",
    "    'Metric / Component': ['Easy Set Hit@1', 'Harder Set Hit@1', 'Refusal Success Rate', 'Prompt Injection Blocked', 'PII Masking Success'],\n",
    "    'Value / Score': ['12/12 (100%)', '8/8 (100%)', '8/8 (100%)', '5/5 (100%)', 'Passed (Clean Real Logs)']\n",
    "}\n",
    "df_rag = pd.DataFrame(rag_data)\n",
    "df_rag"
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

with open("IncidentIQ_Metrics.ipynb", "w", encoding="utf-8") as f:
    json.dump(notebook_content, f, indent=1)

print("Successfully generated IncidentIQ_Metrics.ipynb!")
