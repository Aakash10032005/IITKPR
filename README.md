---

# Kharagpur Data Science Hackathon 2026

## Track A — Long-Context Narrative Consistency System

This project builds a **reproducible reasoning system** to determine whether a **hypothetical backstory** for a character is **globally consistent** with a full novel (100k+ words).

We participate in **Track A**, using **Pathway’s Python framework** for long-context ingestion and retrieval, and a **neuro-symbolic reasoning pipeline** for final decisions.

---

## 🧠 High-Level Idea

For each example:

1. **Input**

   * Full novel text (no truncation)
   * Hypothetical backstory (not part of the novel)

2. **Process**

   * Pathway ingests and indexes the full novel
   * The backstory is decomposed into claims
   * Relevant evidence is retrieved from the novel
   * Claims are evaluated for contradiction and temporal consistency
   * Final decision is made using explicit rules

3. **Output**

   * `1` → Backstory is **consistent**
   * `0` → Backstory **contradicts** the narrative

---

## 🏗️ Project Structure

```
TEAMNAME_KDSH_2026/
│
├── README.md
├── requirements.txt
├── run_pipeline.py
│
├── config/
│   └── config.yaml
│
├── src/
│   ├── pipeline.py
│   ├── pathway_index.py
│   ├── retrieval.py
│   ├── chunking.py
│   ├── claims.py
│   ├── contradiction.py
│   ├── temporal.py
│   ├── aggregation.py
│   ├── llm_utils.py
│   └── utils.py
│
├── data/
│   ├── train.csv
│   ├── test.csv
│   └── novels/
│
└── outputs/
    └── results.csv
```

---

## ⚠️ Environment Requirements (IMPORTANT)

Pathway **does not run natively on Windows**.

You **must** use:

* **WSL2 (Ubuntu 22.04)**
* **Python 3.10**
* VS Code connected to WSL

> Do **NOT** run this in Windows PowerShell.

---

## 🚀 Setup Instructions (First Time)

### 1️⃣ Install WSL2 + Ubuntu

From **PowerShell (Admin)**:

```powershell
wsl --install
```

Restart when prompted, then install **Ubuntu 22.04 LTS** from the Microsoft Store.

---

### 2️⃣ Open project in WSL + VS Code

Open **Ubuntu terminal**, then:

```bash
cd /mnt/c/Yash/IIT\ KGP/Kshitij_IITKGP
code .
```

In VS Code, confirm bottom-left shows:

```
WSL: Ubuntu
```

---

### 3️⃣ Create Python virtual environment

```bash
python3.10 -m venv .venv
source .venv/bin/activate
```

Verify:

```bash
python --version
# Python 3.10.x
```

---

### 4️⃣ Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

## ▶️ Running the Pipeline

From the project root (inside WSL + venv):

```bash
python run_pipeline.py
```

This will:

* build a Pathway vector index over novels
* process each backstory
* generate predictions
* write output to:

```
outputs/results.csv
```

---

## 📄 Output Format

`outputs/results.csv`

```csv
id,prediction
95,1
136,0
...
```

* `1` → consistent
* `0` → contradict

---

## 🧩 How Pathway Is Used (Track A Compliance)

Pathway is used **meaningfully** as the system’s:

* long-context document ingestion engine
* chunking + embedding pipeline
* vector index for evidence retrieval

All reasoning and final decisions are handled **outside** Pathway in Python.

---

## 🧠 Reasoning Architecture (Simplified)

```
Backstory
   ↓
Claim Extraction (LLM)
   ↓
Pathway Retrieval (Full Novel)
   ↓
Contradiction Judge (LLM)
   ↓
Temporal Consistency Judge (LLM)
   ↓
Neuro-Symbolic Aggregation (Rules)
   ↓
Final Label (0 / 1)
```

---

## ❌ Common Mistakes to Avoid

* Running in **Windows PowerShell**
* Using **Python 3.9 or 3.11**
* Installing `pathway` on native Windows
* Forgetting to activate `.venv`
* Upgrading dependencies arbitrarily

---

## 🛠️ Troubleshooting

If you see:

* “This is not the real Pathway package”
  → You are **not in WSL**

If `python --version` shows 3.9
→ You are using system Python, not the venv

---

## 👥 Team Workflow Notes

* Infrastructure (Pathway, chunking) lives in `src/pathway_index.py`
* LLM logic is isolated in:

  * `claims.py`
  * `contradiction.py`
  * `temporal.py`
* Final decisions are **rule-based** (`aggregation.py`)
* Avoid adding extra LLM calls

---

## 📌 TL;DR (for teammates)

```bash
# Inside Ubuntu terminal
cd /mnt/c/.../TEAMNAME_KDSH_2026
source .venv/bin/activate
python run_pipeline.py
```


