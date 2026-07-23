"""
generate_sample_data.py

Generates a small SAMPLE jobs_raw.csv with realistic-looking job posting
text, so you can test extract_skills.py and analyze.py RIGHT NOW without
waiting for API signup approval.

IMPORTANT: This is synthetic test data only, meant to let you verify the
pipeline works end-to-end. For your actual portfolio project, replace this
by running fetch_jobs_api.py with real Adzuna data before you publish
your findings - a recruiter reading "n=300 real postings" matters a lot
more than fake data.

Run: python generate_sample_data.py
"""

import random
import pandas as pd

random.seed(42)

TITLES_BY_LEVEL = {
    "Entry-level": ["Junior Data Analyst", "Data Analyst Intern", "Graduate Data Analyst", "Entry Level Data Analyst"],
    "Mid-level / Unspecified": ["Data Analyst", "Business Data Analyst", "Data Analyst II", "Analytics Associate"],
    "Senior": ["Senior Data Analyst", "Lead Data Analyst", "Principal Data Analyst", "Senior Business Analyst"],
}

DESC_SNIPPETS = {
    "SQL": ["Strong SQL skills required", "Write complex SQL queries", "Experience with MySQL/PostgreSQL"],
    "Excel": ["Advanced Excel including VLOOKUP and pivot tables", "Excel proficiency required"],
    "Python": ["Experience with Python and pandas for data analysis", "Python scripting for automation"],
    "Power BI": ["Build dashboards in Power BI", "Power BI experience preferred"],
    "Tableau": ["Create visualizations using Tableau", "Tableau certification a plus"],
    "Statistics": ["Solid understanding of statistics and hypothesis testing", "Statistical analysis experience"],
    "A/B Testing": ["Design and analyze A/B tests", "Experimentation and A/B testing experience"],
    "Machine Learning": ["Exposure to machine learning models is a plus"],
    "Google Analytics": ["Familiarity with Google Analytics (GA4)"],
    "ETL": ["Build and maintain ETL pipelines", "Experience with data warehouse concepts"],
    "Cloud": ["Experience with AWS or Azure preferred"],
    "Communication": ["Excellent communication and stakeholder management skills", "Present findings to stakeholders"],
}

COMPANIES = ["TCS", "Infosys", "Wipro", "Accenture", "Deloitte", "Genpact", "Capgemini",
             "Cognizant", "HCL Tech", "Fractal Analytics", "Mu Sigma", "EY", "PwC", "KPMG"]
LOCATIONS = ["Bengaluru, India", "Hyderabad, India", "Pune, India", "Gurugram, India",
             "Mumbai, India", "Chennai, India", "Remote, India"]


def random_description(level):
    if level == "Entry-level":
        pool = ["SQL", "Excel", "Communication", "Statistics"]
    elif level == "Senior":
        pool = ["SQL", "Python", "Power BI", "Machine Learning", "ETL", "Cloud", "Communication"]
    else:
        pool = list(DESC_SNIPPETS.keys())

    k = min(len(pool), random.randint(3, 5))
    chosen = random.sample(pool, k=k)
    snippets = [random.choice(DESC_SNIPPETS[c]) for c in chosen]
    return " ".join(snippets)


def main():
    rows = []
    for level, titles in TITLES_BY_LEVEL.items():
        for _ in range(20):
            rows.append({
                "title": random.choice(titles),
                "company": random.choice(COMPANIES),
                "location": random.choice(LOCATIONS),
                "description": random_description(level),
                "salary_min": None,
                "salary_max": None,
                "created": "2026-07-01",
                "redirect_url": "",
            })

    df = pd.DataFrame(rows)
    df.to_csv("jobs_raw.csv", index=False)
    print(f"Generated {len(df)} SAMPLE postings -> jobs_raw.csv")
    print("Remember: replace this with real data from fetch_jobs_api.py before publishing your project!")


if __name__ == "__main__":
    main()
