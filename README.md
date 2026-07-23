# Data Analyst Job Market Skill-Gap Analyzer

**What this is:** I analyzed real Data Analyst job postings to find out what
skills employers actually ask for — which ones are most common, which ones
pair together, and how requirements shift between entry-level and senior
roles. Then I compared the results against my own current skill set to
identify what to prioritize learning next.

## Why I built this
Most portfolio projects analyze someone else's retail/sales dataset. I
wanted a project that (a) used data I collected myself, and (b) actually
solved a real problem I have — figuring out what to learn next as I break
into data analytics.

## Tools & Skills Used
- **Python** (requests, pandas) — data collection and cleaning
- **Regex-based text tagging** — a lightweight, explainable NLP approach to
  extract skill mentions from unstructured job description text
- **Matplotlib** — visualization
- **Adzuna Job Search API** — real, legally-sourced job posting data (chose
  this over scraping LinkedIn/Naukri directly, which risks ToS violations)

## Pipeline
```
fetch_jobs_api.py  -->  jobs_raw.csv
        |
        v
extract_skills.py  -->  jobs_tagged.csv
        |
        v
   analyze.py  -->  charts (.png) + findings.md
```

## How to run it

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Get real data (recommended) — sign up free at
   https://developer.adzuna.com/, create a `.env` file with your
   `ADZUNA_APP_ID` and `ADZUNA_APP_KEY`, then run:
   ```
   python fetch_jobs_api.py
   ```
   *(Or, to test the pipeline immediately without signing up anywhere,
   run `python generate_sample_data.py` instead — it creates a synthetic
   jobs_raw.csv so you can see the whole thing work. Swap in real data
   before publishing your final results.)*

3. Tag each posting with the skills it mentions:
   ```
   python extract_skills.py
   ```

4. Before running the last step, open `analyze.py` and edit the
   `MY_SKILLS` list near the top to reflect your actual current skills —
   this powers the personal skill-gap chart.

5. Run the analysis:
   ```
   python analyze.py
   ```
   This produces:
   - `skill_frequency.png` — overall skill demand
   - `skill_by_experience.png` — how requirements shift by seniority
   - `skill_pairs.png` — which skills are commonly asked for together
   - `my_skill_gap.png` — your skills vs. market demand
   - `findings.md` — a written summary of key insights

## Key Findings
*(Replace this section with YOUR actual findings once you run it on real
data — this is what recruiters and interviewers will read first.)*

- Example format: "X% of postings required SQL, making it the single most
  in-demand skill — more common than Python or any BI tool."
- Example: "Entry-level postings emphasized Excel and communication skills,
  while senior postings shifted toward cloud platforms and ETL pipelines."
- Example: "Based on the gap analysis, [skill] appeared in over 40% of
  postings but wasn't part of my current skill set — so I'm prioritizing
  it next."

## What I'd improve with more time
- Expand the skill dictionary with synonyms and more tools
- Use a proper NLP library (spaCy) instead of regex for more nuanced
  extraction (e.g., distinguishing "R" the language from stray letters)
- Pull data across multiple countries/regions to compare markets
- Automate this to re-run weekly and track how demand shifts over time

## Files in this project
| File | Purpose |
|---|---|
| `fetch_jobs_api.py` | Pulls real job data from Adzuna API |
| `fetch_jobs_scraper_backup.py` | Backup data source (RemoteOK, ToS-safe) |
| `generate_sample_data.py` | Creates synthetic test data for quick testing |
| `extract_skills.py` | Tags postings with skill keywords |
| `analyze.py` | Generates charts and findings |
| `requirements.txt` | Python dependencies |
