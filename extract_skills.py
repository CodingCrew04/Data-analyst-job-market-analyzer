"""
extract_skills.py

Reads jobs_raw.csv and tags each job posting with which skills/tools it
mentions, using keyword matching against a curated skill dictionary.

This is "basic NLP" - not deep learning, just careful keyword matching -
but it's exactly the kind of pragmatic approach a real analyst uses, and
you can explain every line of it in an interview.

Run: python extract_skills.py
Input:  jobs_raw.csv
Output: jobs_tagged.csv (original columns + one True/False column per skill)
"""

import re
import pandas as pd

# ---------------------------------------------------------------------------
# Skill dictionary: skill_name -> [regex patterns to match]
# Feel free to edit this list - adding/removing skills IS you doing real
# analyst work (deciding what's worth measuring).
# ---------------------------------------------------------------------------
SKILL_PATTERNS = {
    "SQL": [r"\bsql\b", r"mysql", r"postgresql", r"postgres", r"t-sql", r"pl/sql"],
    "Excel": [r"\bexcel\b", r"vlookup", r"pivot table"],
    "Python": [r"\bpython\b", r"pandas", r"numpy"],
    "Power BI": [r"power ?bi"],
    "Tableau": [r"tableau"],
    "Statistics": [r"statistic", r"hypothesis test", r"regression analysis"],
    "A/B Testing": [r"a/b test", r"ab test", r"experimentation"],
    "Machine Learning": [r"machine learning", r"\bml\b(?!\w)"],
    "Google Analytics": [r"google analytics", r"\bga4\b"],
    "Data Visualization": [r"data visuali[sz]ation", r"dashboard"],
    "ETL": [r"\betl\b", r"data pipeline", r"data warehouse"],
    "Cloud": [r"\baws\b", r"azure", r"google cloud", r"\bgcp\b"],
    "Communication": [r"stakeholder", r"communication skills", r"presentation skills"],
}


def tag_row(text: str) -> dict:
    text = (text or "").lower()
    return {
        skill: any(re.search(pat, text) for pat in patterns)
        for skill, patterns in SKILL_PATTERNS.items()
    }


def experience_level(title: str) -> str:
    t = (title or "").lower()
    if any(w in t for w in ["senior", "sr.", "lead", "principal"]):
        return "Senior"
    if any(w in t for w in ["junior", "jr.", "entry", "graduate", "intern"]):
        return "Entry-level"
    return "Mid-level / Unspecified"


def main():
    df = pd.read_csv("jobs_raw.csv")
    df["full_text"] = df["title"].fillna("") + " " + df["description"].fillna("")

    tags = df["full_text"].apply(tag_row).apply(pd.Series)
    df = pd.concat([df, tags], axis=1)

    df["experience_level"] = df["title"].apply(experience_level)

    df.drop(columns=["full_text"]).to_csv("jobs_tagged.csv", index=False)
    print(f"Tagged {len(df)} postings across {len(SKILL_PATTERNS)} skills.")
    print("Saved to jobs_tagged.csv")


if __name__ == "__main__":
    main()
