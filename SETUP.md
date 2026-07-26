# Setup Guide

This project is **Codespaces-first**. A devcontainer pins Python 3.11 and installs
everything automatically, so you avoid local corporate-policy blocks and
bleeding-edge Python wheel issues.

## Option A — GitHub Codespaces (recommended)

1. Push this repo to GitHub (see below).
2. On the repo page: green **`< > Code`** -> **Codespaces** tab -> **Create codespace on main**.
3. Wait for the container to build. The devcontainer automatically runs:
   - `pip install -r requirements.txt`
   - `python -m app.build_index`
4. Add your key:
   ```bash
   cp .env.example .env
   # open .env, paste your Groq key (https://console.groq.com/keys), save
   ```
5. Chat:
   ```bash
   python -m app.cli
   ```
6. Run the eval harness:
   ```bash
   python -m evals.run_eval
   ```

### Codespaces budget tips
- The install here is **light** (no torch/faiss) — startup is fast.
- **Stop** the codespace when done (don't delete it) so you don't re-install next time.

## Option B — Local (only if pip isn't policy-blocked)

Use `python -m pip` (not bare `pip`) if your machine blocks `pip.exe`:
```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
python -m app.build_index
python -m app.cli
```
Works on Python 3.11–3.14 because retrieval is pure-Python (no heavy wheels).

## Push to GitHub

```bash
git init
git add .
git commit -m "feat: Engineering Software Discovery Agent v1.1 (lightweight BM25 + devcontainer)"
git branch -M main
git remote add origin https://github.com/james75x2-design/eng-software-discovery-agent.git
git push -u origin main
```
Create the empty repo on github.com first (no README/gitignore) so the push isn't rejected.
