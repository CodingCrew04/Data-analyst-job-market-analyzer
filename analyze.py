"""
analyze.py

Reads jobs_tagged.csv and produces:
1. Skill demand frequency chart (skill_frequency.png)
2. Skill demand by experience level (skill_by_experience.png)
3. Top skill co-occurrence pairs (skill_pairs.png)
4. A printed markdown summary of key findings (findings.md)
5. Your personal skill-gap chart (edit MY_SKILLS below first!)

Run: python analyze.py
"""

import pandas as pd
import matplotlib.pyplot as plt
from itertools import combinations
from collections import Counter

# ---------------------------------------------------------------------------
# EDIT THIS: list the skills YOU currently have, so the script can show your
# personal gap vs market demand. Use the same skill names as in extract_skills.py
# ---------------------------------------------------------------------------
MY_SKILLS = ["Excel", "SQL", "Power BI", "Statistics","Machine Learning","Python","Communication"]

SKILL_COLUMNS = [
    "SQL", "Excel", "Python", "Power BI", "Tableau",
    "Statistics", "A/B Testing", "Machine Learning", "Google Analytics",
    "Data Visualization", "ETL", "Cloud", "Communication",
]


def load_data():
    df = pd.read_csv("jobs_tagged.csv")
    for col in SKILL_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(bool)
    return df


def skill_frequency_chart(df):
    total = len(df)
    freq = {s: df[s].sum() / total * 100 for s in SKILL_COLUMNS if s in df.columns}
    freq = dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))

    plt.figure(figsize=(9, 6))
    plt.barh(list(freq.keys())[::-1], list(freq.values())[::-1], color="#4C72B0")
    plt.xlabel("% of job postings mentioning this skill")
    plt.title(f"Skill Demand in Data Analyst Job Postings (n={total})")
    plt.tight_layout()
    plt.savefig("skill_frequency.png", dpi=150)
    plt.close()
    return freq


def skill_by_experience_chart(df):
    levels = ["Entry-level", "Mid-level / Unspecified", "Senior"]
    top_skills = ["SQL", "Excel", "Python", "Power BI", "Tableau", "Statistics"]

    fig, ax = plt.subplots(figsize=(10, 6))
    width = 0.25
    x = range(len(top_skills))

    for i, level in enumerate(levels):
        subset = df[df["experience_level"] == level]
        n = len(subset) if len(subset) > 0 else 1
        pcts = [subset[s].sum() / n * 100 if s in subset.columns else 0 for s in top_skills]
        ax.bar([p + i * width for p in x], pcts, width, label=level)

    ax.set_xticks([p + width for p in x])
    ax.set_xticklabels(top_skills)
    ax.set_ylabel("% of postings in that experience level")
    ax.set_title("Skill Demand by Experience Level")
    ax.legend()
    plt.tight_layout()
    plt.savefig("skill_by_experience.png", dpi=150)
    plt.close()


def skill_pairs_chart(df):
    present_cols = [c for c in SKILL_COLUMNS if c in df.columns]
    pair_counts = Counter()

    for _, row in df.iterrows():
        present = [s for s in present_cols if row[s]]
        for pair in combinations(sorted(present), 2):
            pair_counts[pair] += 1

    top_pairs = pair_counts.most_common(8)
    labels = [f"{a} + {b}" for (a, b), _ in top_pairs]
    counts = [c for _, c in top_pairs]

    plt.figure(figsize=(9, 6))
    plt.barh(labels[::-1], counts[::-1], color="#55A868")
    plt.xlabel("Number of postings mentioning both skills")
    plt.title("Most Common Skill Combinations")
    plt.tight_layout()
    plt.savefig("skill_pairs.png", dpi=150)
    plt.close()
    return top_pairs


def my_gap_chart(freq):
    skills = list(freq.keys())
    market_pct = [freq[s] for s in skills]
    have = [100 if s in MY_SKILLS else 0 for s in skills]

    fig, ax = plt.subplots(figsize=(9, 6))
    y = range(len(skills))
    ax.barh(y, market_pct, color="#dddddd", label="Market demand %")
    ax.barh(y, [min(m, h) for m, h in zip(market_pct, have)], color="#C44E52", label="You have this skill")
    ax.set_yticks(y)
    ax.set_yticklabels(skills)
    ax.set_xlabel("% of postings requiring this skill")
    ax.set_title("Your Skills vs Market Demand")
    ax.legend()
    plt.tight_layout()
    plt.savefig("my_skill_gap.png", dpi=150)
    plt.close()


def write_findings(df, freq, top_pairs):
    total = len(df)
    top5 = list(freq.items())[:5]
    gaps = [s for s in freq if freq[s] > 30 and s not in MY_SKILLS]

    lines = []
    lines.append("# Key Findings: Data Analyst Job Market Analysis\n")
    lines.append(f"Based on {total} real job postings analyzed.\n")
    lines.append("## Top 5 most in-demand skills\n")
    for s, pct in top5:
        lines.append(f"- **{s}**: appears in {pct:.1f}% of postings")
    lines.append("\n## Most common skill combinations\n")
    for (a, b), c in top_pairs[:5]:
        lines.append(f"- {a} + {b}: {c} postings require both together")
    lines.append("\n## Your skill gap (skills in >30% of postings that you don't have yet)\n")
    if gaps:
        for g in gaps:
            lines.append(f"- {g} ({freq[g]:.1f}% of postings)")
    else:
        lines.append("- No major gaps detected against your current MY_SKILLS list.")
    lines.append("\n## Suggested next skill to learn\n")
    if gaps:
        lines.append(f"Based on frequency, prioritize: **{gaps[0]}**")

    with open("findings.md", "w") as f:
        f.write("\n".join(lines))
    print("\n".join(lines))


def main():
    df = load_data()
    freq = skill_frequency_chart(df)
    skill_by_experience_chart(df)
    top_pairs = skill_pairs_chart(df)
    my_gap_chart(freq)
    write_findings(df, freq, top_pairs)
    print("\nCharts saved: skill_frequency.png, skill_by_experience.png, skill_pairs.png, my_skill_gap.png")
    print("Findings saved: findings.md")


if __name__ == "__main__":
    main()
