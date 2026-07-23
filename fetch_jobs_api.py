"""
fetch_jobs_api.py

Fetches real Data Analyst job postings using the Adzuna Job Search API (free, legal).

SETUP (takes 5 minutes):
1. Go to https://developer.adzuna.com/ and click "Register" (free).
2. After registering, go to your dashboard -> you'll see an APP_ID and APP_KEY.
3. Create a file called `.env` in this same folder with these two lines:
       ADZUNA_APP_ID=your_app_id_here
       ADZUNA_APP_KEY=your_app_key_here
4. Run: python fetch_jobs_api.py

This will save ~200-300 job postings (title, company, location, description,
salary if available, posted date) into jobs_raw.csv

Why Adzuna instead of scraping LinkedIn/Naukri/Indeed directly?
- Scraping those sites can violate their Terms of Service and get your IP blocked.
- Adzuna is a free, official API meant for exactly this kind of use - safer,
  more reliable, and honestly a better thing to say in an interview:
  "I used a public job search API" > "I scraped LinkedIn".
- Adzuna has an India endpoint (country code 'in') with real local listings.
"""

import os
import time
import requests
import pandas as pd
from dotenv import load_dotenv

load_dotenv()

APP_ID = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")

# Change this to target a different role/market
COUNTRY = "in"          # 'in' = India, 'gb' = UK, 'us' = USA, etc.
JOB_TITLE_QUERY = "data analyst"
RESULTS_PER_PAGE = 50
PAGES_TO_FETCH = 6      # 6 pages x 50 = up to 300 postings

BASE_URL = f"https://api.adzuna.com/v1/api/jobs/{COUNTRY}/search"


def fetch_page(page_num: int) -> list:
    params = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": RESULTS_PER_PAGE,
        "what": JOB_TITLE_QUERY,
        "content-type": "application/json",
    }
    url = f"{BASE_URL}/{page_num}"
    resp = requests.get(url, params=params, timeout=20)
    resp.raise_for_status()
    data = resp.json()
    return data.get("results", [])


def main():
    if not APP_ID or not APP_KEY:
        print("ERROR: Missing ADZUNA_APP_ID or ADZUNA_APP_KEY.")
        print("Create a .env file in this folder - see the instructions at the top of this script.")
        return

    all_jobs = []
    for page in range(1, PAGES_TO_FETCH + 1):
        print(f"Fetching page {page}...")
        try:
            results = fetch_page(page)
        except requests.HTTPError as e:
            print(f"Stopped early - API returned an error: {e}")
            break

        if not results:
            print("No more results.")
            break

        for job in results:
            all_jobs.append({
                "title": job.get("title", ""),
                "company": (job.get("company") or {}).get("display_name", ""),
                "location": (job.get("location") or {}).get("display_name", ""),
                "description": job.get("description", ""),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "created": job.get("created", ""),
                "redirect_url": job.get("redirect_url", ""),
            })

        time.sleep(1)  # be polite to the API

    df = pd.DataFrame(all_jobs).drop_duplicates(subset=["title", "company", "description"])
    out_path = "jobs_raw.csv"
    df.to_csv(out_path, index=False)
    print(f"\nSaved {len(df)} unique job postings to {out_path}")


if __name__ == "__main__":
    main()
