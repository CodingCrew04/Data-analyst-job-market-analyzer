"""
fetch_jobs_scraper_backup.py

BACKUP OPTION ONLY - use fetch_jobs_api.py first, this is a fallback.

This scrapes public "RemoteOK" job listings (remoteok.com) which explicitly
allows scraping/has a public JSON feed for developers - unlike LinkedIn,
Naukri or Indeed, which actively block scrapers and can violate their ToS
if you scrape them directly. Do NOT point this script at LinkedIn/Naukri/
Indeed - it's likely to get blocked and isn't worth the legal/ethical risk
for a portfolio project.

RemoteOK provides a free public JSON endpoint at remoteok.com/api which is
explicitly intended for this kind of use.

Run: python fetch_jobs_scraper_backup.py
Saves results to jobs_raw.csv (same format as the API script, so the rest
of the pipeline - extract_skills.py, analyze.py - works unchanged).
"""

import requests
import pandas as pd

URL = "https://remoteok.com/api"
HEADERS = {"User-Agent": "Mozilla/5.0 (portfolio-project; personal use)"}


def main():
    print("Fetching from RemoteOK public API...")
    resp = requests.get(URL, headers=HEADERS, timeout=20)
    resp.raise_for_status()
    data = resp.json()

    # First item is usually a metadata/legal notice, skip it
    jobs = [item for item in data if isinstance(item, dict) and "position" in item]

    filtered = [
        j for j in jobs
        if "data" in j.get("position", "").lower()
    ]

    rows = []
    for job in filtered:
        rows.append({
            "title": job.get("position", ""),
            "company": job.get("company", ""),
            "location": job.get("location", "Remote"),
            "description": job.get("description", ""),
            "salary_min": job.get("salary_min"),
            "salary_max": job.get("salary_max"),
            "created": job.get("date", ""),
            "redirect_url": job.get("url", ""),
        })

    df = pd.DataFrame(rows).drop_duplicates(subset=["title", "company"])
    df.to_csv("jobs_raw.csv", index=False)
    print(f"Saved {len(df)} postings to jobs_raw.csv")

    if len(df) < 30:
        print("\nNote: RemoteOK has fewer Data Analyst postings than a full job board.")
        print("For more volume, use fetch_jobs_api.py with Adzuna instead.")


if __name__ == "__main__":
    main()
