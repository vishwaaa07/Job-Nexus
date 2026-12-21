# JobNexus

JobNexus compares a candidate's skills or an institute's syllabus with the skills expected for a target role. The AI Skill Extractor can suggest suitable roles and study topics for skill gaps. Syllabus Review identifies uncovered role requirements and suggests syllabus topics that could be added; it does not suggest roles. The app also includes a home page and District Planner.

## Project layout

```text
backend/     Flask API and the document, model, comparison, and job search logic
data/        Skill catalog and cached job demand data
docs/        Product scope and data notes
frontend/    React and Vite interface
scripts/     Optional model and job service checks, plus sample-data tools
```

The frontend calls the Flask API at `http://127.0.0.1:5000`. The Vite development server runs at `http://127.0.0.1:5173`.

## 1. Install the tools

Install Python 3 and Node.js, then open PowerShell in this project folder.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
cd frontend
npm install
cd ..
```

## 2. Add your API keys

Create your private local settings file from the safe template:

```powershell
Copy-Item .env.example .env
notepad .env
```

Paste each provider key after the matching `=` and save the file. Keep `.env` on your computer. Git ignores it. `.env.example` contains variable names and defaults only, so it is safe to upload.

| Variable | Required? | What it is for |
| --- | --- | --- |
| `LLM_API_KEY` | For AI features | API key for the model provider. Groq is the default provider. |
| `LLM_BASE_URL` | No | Model API address. Leave the Groq default unless using a compatible provider. |
| `LLM_MODEL` | No | Model name available from that provider. |
| `JSEARCH_API_KEY` | No | Optional JSearch key from RapidAPI or OpenWeb Ninja. OpenWeb Ninja keys begin with `ak_`. |
| `JOOBLE_API_KEY` | No | Optional Jooble key. |

Leave job search keys blank to run without live job listing data. If you use Google Gemini or another OpenAI-compatible model endpoint, update the model URL and model name to values supported by that provider.

## 3. Start the app

Open two PowerShell terminals in the project folder.

In the first terminal, start the API:

```powershell
.\.venv\Scripts\python.exe backend\run.py
```

In the second terminal, start the website:

```powershell
cd frontend
npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173).

## 4. Upload the project to GitHub

First, make sure your real keys are only in `.env`. Do not add `.env`, virtual environments, `node_modules`, generated databases, or cache files to GitHub. The included `.gitignore` already excludes these local files.

From the project folder, run:

```powershell
git init
git add .
git status
```

Review the `git status` output. Confirm that `.env` is not listed, then commit the project:

```powershell
git commit -m "Prepare JobNexus project"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

Create an empty repository on GitHub first and replace the remote URL with its URL. If Git says the remote already exists, use `git remote set-url origin YOUR-REPOSITORY-URL` instead.

## Optional checks

After adding keys, these commands check the model and job search connections:

```powershell
.\.venv\Scripts\python.exe scripts\check_model.py
.\.venv\Scripts\python.exe scripts\check_jobs.py "data analyst" Pune
```

## Data and service notes

- Without a job search key, role requirements use the model's general knowledge and are labelled that way.
- Skill levels are entered by the person and are not verified.
- Job service free tiers have their own usage limits.
- Job results are cached in `data/demand_cache.json` for seven days.
- When a hosted model is configured, document text is sent to that provider. Use sample documents for demos.
