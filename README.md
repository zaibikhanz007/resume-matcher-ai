# Resume Matcher AI

A reproducible, CPU-friendly foundation for a resume-matching project. Week 1 provides deterministic synthetic candidates, job postings, and application outcomes. No paid API keys are required.

## Requirements

- Python 3.12
- Git

## 3-step setup

### 1. Create and activate a virtual environment

**Windows PowerShell**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies and generate the data

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
$env:PYTHONPATH="src"
python -m matcher.data_gen
```

The generator writes three JSONL files to `data/synthetic/`:
- `candidates.jsonl` — 300 candidate profiles
- `jobs.jsonl` — 60 job postings
- `outcomes.jsonl` — 1,200 application outcomes

The default seed is `42`. To use another seed:
```bash
python -m matcher.data_gen --seed 42
```

### 3. Run tests

**Windows PowerShell**
```powershell
$env:PYTHONPATH="src"
pytest -q
```

**macOS / Linux**
```bash
PYTHONPATH=src pytest -q
```

The tests verify record counts, valid references, and byte-identical JSONL output across repeated runs with the same seed.

## Data design

- Profiles include mixed skill casing, whitespace, aliases (for example `Node.js` / `NodeJS`), and sparse fresh-graduate profiles.
- Application timestamps span approximately six months from June through November 2026.
- `shortlisted` is a synthetic 0/1 outcome influenced by skill overlap and experience, with random variation. It is demo data, not a real hiring decision model.

## Repository layout

```text
resume-matcher-ai/
├── src/matcher/
│   ├── __init__.py
│   ├── data_gen.py
│   ├── taxonomy/
│   ├── ranking/
│   ├── safety/
│   └── api/
├── tests/
│   └── test_data_gen.py
├── data/synthetic/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

The `taxonomy`, `ranking`, `safety`, and `api` folders are reserved for later weeks.
