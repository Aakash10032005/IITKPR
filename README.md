# KDSH 2026 - Track A: Long-Context Narrative Consistency System

A neuro-symbolic reasoning system that determines whether a hypothetical character backstory is **globally consistent** with a full novel (100k+ words).

## 🎯 What It Does

Given:
- A full novel text (e.g., *The Count of Monte Cristo*, *In Search of the Castaways*)
- A hypothetical backstory about a character

The system outputs:
- `1` → Backstory is **consistent** with the novel
- `0` → Backstory **contradicts** the narrative

---

## 🚀 Quick Start

### 1. Clone & Navigate
```bash
cd e:\Kshitij_IITKGP
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Set Up API Key

Create a `.env` file in the project root:
```
OPENROUTER_API_KEY=your-openrouter-api-key-here
```

Get your API key from: https://openrouter.ai/keys

### 4. Run the Pipeline
```bash
python run_pipeline.py
```

### 5. View Results
```bash
type outputs\results.csv
```

---

## 📂 Project Structure

```
Kshitij_IITKGP/
├── .env                    # Your API key (create this)
├── .env.example            # Template for environment variables
├── requirements.txt        # Python dependencies
├── run_pipeline.py         # Entry point
├── config/
│   └── config.yaml         # Model parameters & thresholds
├── data/
│   ├── train.csv           # Training examples (80 rows)
│   ├── test.csv            # Test examples (60 rows)
│   └── Books/              # Novel text files
│       ├── In search of the castaways.txt
│       └── The Count of Monte Cristo.txt
├── src/
│   ├── pipeline.py         # Main orchestration
│   ├── pathway_index.py    # Vector indexing (semantic search)
│   ├── retrieval.py        # Evidence retrieval
│   ├── chunking.py         # Text chunking (800 words, 200 overlap)
│   ├── claims.py           # Claim extraction from backstory
│   ├── contradiction.py    # Contradiction detection
│   ├── temporal.py         # Temporal consistency check
│   ├── aggregation.py      # Final decision rules
│   ├── llm_utils.py        # OpenRouter API client
│   └── utils.py            # Utility functions
└── outputs/
    └── results.csv         # Predictions output
```

---

## 🔧 Configuration

Edit `config/config.yaml`:

```yaml
defaults:
  k_retrieval: 5              # Top-k evidence chunks to retrieve
  similarity_threshold: 0.75  # Minimum similarity for evidence
  contradiction_threshold: 0.5 # Score above = contradiction
  temporal_threshold: 0.5     # Score below = temporal issue
```

---

## 🧠 How It Works

```
                    ┌─────────────────┐
                    │   Backstory     │
                    └────────┬────────┘
                             ▼
                    ┌─────────────────┐
                    │ Claim Extraction│ (LLM)
                    │ "Split into     │
                    │  atomic facts"  │
                    └────────┬────────┘
                             ▼
    ┌────────────────────────┴────────────────────────┐
    │                                                  │
    ▼                                                  ▼
┌─────────────────┐                        ┌─────────────────┐
│  Novel Index    │◄───── Query ──────────│    Each Claim   │
│ (Vector Search) │                        └────────┬────────┘
└────────┬────────┘                                 │
         │                                          │
         ▼                                          ▼
┌─────────────────┐                        ┌─────────────────┐
│    Evidence     │                        │ Contradiction   │ (LLM)
│   Retrieval     │───────────────────────►│     Judge       │
└─────────────────┘                        └────────┬────────┘
                                                    │
                                                    ▼
                                           ┌─────────────────┐
                                           │   Temporal      │ (LLM)
                                           │   Consistency   │
                                           └────────┬────────┘
                                                    │
                                                    ▼
                                           ┌─────────────────┐
                                           │  Aggregation    │ (Rules)
                                           │  Final Decision │
                                           └────────┬────────┘
                                                    │
                                                    ▼
                                              0 or 1
```

---

## 🔑 API Configuration

This project uses **OpenRouter** for LLM access. OpenRouter provides access to multiple models through a single API.

### Setting the API Key

**Option 1: Environment File (Recommended)**
```bash
# Create .env file
echo OPENROUTER_API_KEY=sk-or-v1-your-key > .env
```

**Option 2: Command Line (Temporary)**
```powershell
$env:OPENROUTER_API_KEY="sk-or-v1-your-key"
python run_pipeline.py
```

### Model Used

Default: `meta-llama/llama-3.2-3b-instruct:free`

To change the model, edit `src/llm_utils.py`:
```python
DEFAULT_MODEL = "openai/gpt-3.5-turbo"  # or any OpenRouter model
```

### Rate Limits (Free Tier)

- 50 requests/day
- 16 requests/minute

The system automatically falls back to **heuristic scoring** when rate limits are hit.

---

## 📊 Output Format

`outputs/results.csv`:
```csv
id,prediction
95,1
136,0
59,1
...
```

- `id`: Example identifier from test.csv
- `prediction`: 1 (consistent) or 0 (contradict)

---

## 🛠️ Troubleshooting

| Issue | Solution |
|-------|----------|
| `OPENROUTER_API_KEY not set` | Create `.env` file with your key |
| `Rate limit exceeded` | Wait or add credits at openrouter.ai |
| `No .txt files found` | Ensure novels are in `data/Books/` |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |

---

## 📦 Dependencies

- `openai>=1.0.0` - OpenRouter API client
- `sentence-transformers` - Text embeddings
- `pandas` - Data handling
- `pyyaml` - Config parsing
- `python-dotenv` - Environment variables
- `numpy` - Vector operations

---

## 👥 Team

**KDSH 2026 - Track A**

---

## 📄 License

MIT
