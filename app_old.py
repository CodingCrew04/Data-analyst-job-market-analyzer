"""
app.py# THIS IS COPY VERSION

An interactive web version of the Data Analyst Job Market Analyzer.

Instead of editing MY_SKILLS in a script and re-running it, ANY visitor
can open this as a website, tick the skills they have, and instantly see
their personal skill-gap chart against real job market data.

This turns the project from "a personal analysis" into "a reusable tool" -
a much stronger portfolio piece, and it also shows web development skills
(building and deploying an interactive app), not just data analysis.

HOW TO RUN LOCALLY:
    streamlit run app.py

HOW TO DEPLOY PUBLICLY (free):
    See the "Deploying this publicly" section in README.md
"""

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st
st.markdown("""
<style>

/* Main background */
.stApp{
    background-color:#0F172A;
}

/* Header */
.main-title{
    font-size:52px;
    font-weight:800;
    color:white;
    text-align:center;
    margin-bottom:10px;
}

.subtitle{
    font-size:20px;
    color:#CBD5E1;
    text-align:center;
    margin-bottom:40px;
}

/* Cards */
.metric-card{
    background:#1E293B;
    padding:25px;
    border-radius:18px;
    text-align:center;
    border:1px solid #334155;
}

.metric-card h2{
    color:#38BDF8;
    margin:0;
}

.metric-card p{
    color:white;
    font-size:18px;
}

</style>
""", unsafe_allow_html=True)

SKILL_COLUMNS = [
    "SQL", "Excel", "Python", "Power BI", "Tableau",
    "Statistics", "A/B Testing", "Machine Learning", "Google Analytics",
    "Data Visualization", "ETL", "Cloud", "Communication",
]

st.set_page_config(
    page_title="Data Analyst Job Market Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


@st.cache_data
def load_data():
    df = pd.read_csv("jobs_tagged.csv")
    for col in SKILL_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype(bool)
    return df


def compute_frequency(df):
    total = len(df)
    freq = {s: df[s].sum() / total * 100 for s in SKILL_COLUMNS if s in df.columns}
    return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))


df = load_data()
freq = compute_frequency(df)
total_postings = len(df)

#st.title("📊 Data Analyst Job Market Analyzer")
st.markdown("""
<div class="main-title">
📊 Data Analyst Job Market Analyzer
</div>

<div class="subtitle">
Analyze <b>290+ Real Job Postings</b><br><br>

📈 Discover the most in-demand skills<br>
🎯 Compare your profile with the market<br>
🚀 Identify your skill gap instantly
</div>
""", unsafe_allow_html=True)
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="📄 Jobs Analyzed",
        value=total_postings
    )

with col2:
    st.metric(
        label="🛠 Skills Tracked",
        value=len(SKILL_COLUMNS)
    )

with col3:
    st.metric(
        label="🔥 Top Skill",
        value="SQL"
    )

with col4:
    st.metric(
        label="💼 Career",
        value="Data Analyst"
    )

st.markdown("---")
# ---------------------------------------------------------------------------
# Section 1: Overall market demand (same for every visitor)
# ---------------------------------------------------------------------------
st.header("What skills are employers actually asking for?")

col1, col2 = st.columns([2, 1])

with col1:
    fig, ax = plt.subplots(figsize=(8, 6))
    skills = list(freq.keys())
    values = list(freq.values())
    ax.barh(skills[::-1], values[::-1], color="#4C72B0")
    ax.set_xlabel("% of job postings mentioning this skill")
    st.pyplot(fig)

with col2:
    st.markdown("**Top 5 skills**")
    for s, pct in list(freq.items())[:5]:
        st.metric(label=s, value=f"{pct:.1f}%")

# ---------------------------------------------------------------------------
# Section 2: Skill demand by experience level
# ---------------------------------------------------------------------------
st.header("How do requirements change by seniority?")

levels = ["Entry-level", "Mid-level / Unspecified", "Senior"]
top_skills = ["SQL", "Excel", "Python", "Power BI", "Tableau", "Statistics"]

fig2, ax2 = plt.subplots(figsize=(10, 5))
width = 0.25
x = range(len(top_skills))
for i, level in enumerate(levels):
    subset = df[df["experience_level"] == level] if "experience_level" in df.columns else df.iloc[0:0]
    n = len(subset) if len(subset) > 0 else 1
    pcts = [subset[s].sum() / n * 100 if s in subset.columns else 0 for s in top_skills]
    ax2.bar([p + i * width for p in x], pcts, width, label=level)
ax2.set_xticks([p + width for p in x])
ax2.set_xticklabels(top_skills)
ax2.set_ylabel("% of postings")
ax2.legend()
st.pyplot(fig2)

# ---------------------------------------------------------------------------
# Section 3: Interactive - visitor picks THEIR OWN skills
# ---------------------------------------------------------------------------
st.header("🎯 See YOUR personal skill gap")
st.markdown("Select the skills you currently have, and see how you stack up against real market demand.")

my_skills = st.multiselect(
    "Your current skills:",
    options=SKILL_COLUMNS,
    default=["SQL", "Excel"],
)
market_match = len(my_skills) / len(SKILL_COLUMNS) * 100

missing_skills = [
    skill for skill in SKILL_COLUMNS
    if skill not in my_skills
]

st.markdown("### 🚀 Recommended Skills to Learn")

for skill in missing_skills:
    st.write(f"❌ {skill}")

# --------- YAHAN SE NEW CODE START ---------

if market_match >= 80:
    st.success("🎉 Excellent! Your profile matches current market demand.")

elif market_match >= 60:
    st.info("👍 Good foundation. Learn a few more tools to become more competitive.")

elif market_match >= 40:
    st.warning("⚠️ You're halfway there. Focus on high-demand analytics tools.")

else:
    st.error("🚀 Start with SQL, Excel, Python and Power BI for faster growth.")

if my_skills: 
    
    fig3, ax3 = plt.subplots(figsize=(9, 6))
    y = range(len(skills))
    market_pct = [freq[s] for s in skills]
    have = [100 if s in my_skills else 0 for s in skills]
    ax3.barh(y, market_pct, color="#dddddd", label="Market demand %")
    ax3.barh(y, [min(m, h) for m, h in zip(market_pct, have)], color="#C44E52", label="You have this skill")
    ax3.set_yticks(y)
    ax3.set_yticklabels(skills)
    ax3.set_xlabel("% of postings requiring this skill")
    ax3.legend()
    st.pyplot(fig3)

    gaps = [s for s in freq if freq[s] > 15 and s not in my_skills]
    if gaps:
        st.warning(
            f"**Suggested skill to prioritize next:** {gaps[0]} "
            f"(appears in {freq[gaps[0]]:.1f}% of postings, but not in your current skill set)"
        )
    else:
        st.success("Your current skills already cover the most in-demand areas well!")
else:
    st.info("Select at least one skill above to see your personalized gap chart.")

st.markdown("---")
st.caption(
    "Built as a portfolio project analyzing real job market data. "
    "Source code and methodology: see the project README."
)
