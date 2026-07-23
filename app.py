"""
Data Analyst Job Market Analyzer - v3.3
Adds Resume Analyzer (ATS-style keyword matcher) on top of v3.2
"""

import re
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import pdfplumber
from itertools import combinations
from collections import Counter

st.set_page_config(page_title="Data Analyst Job Market Analyzer", page_icon="📊", layout="wide")

SKILL_COLUMNS = [
    "SQL", "Excel", "Python", "Power BI", "Tableau",
    "Statistics", "A/B Testing", "Machine Learning",
    "Google Analytics", "Data Visualization",
    "ETL", "Cloud", "Communication"
]

ACCENT = "#6C5CE7"
GAP_COLOR = "#FF6B6B"

st.markdown("""
    <style>
    .hero {
        padding: 2rem;
        border-radius: 16px;
        background: linear-gradient(135deg, #6C5CE7 0%, #00CEC9 100%);
        margin-bottom: 1.5rem;
    }
    .hero h1 { color: white; font-size: 2.2rem; margin-bottom: 0.3rem; }
    .hero p { color: rgba(255,255,255,0.9); font-size: 1.05rem; margin: 0; }
    div[data-testid="stMetric"] {
        background: #1E1E2E;
        border-radius: 12px;
        padding: 0.8rem 1rem;
        border-left: 4px solid #6C5CE7;
    }
    </style>
""", unsafe_allow_html=True)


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


def extract_pdf_text(uploaded_file) -> str:
    text_parts = []
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n".join(text_parts)


def detect_skills_in_text(text: str) -> dict:
    text = (text or "").lower()
    return {
        skill: any(re.search(pat, text) for pat in patterns)
        for skill, patterns in SKILL_PATTERNS.items()
    }


@st.cache_data
def load_data():
    df = pd.read_csv("jobs_tagged.csv")
    for c in SKILL_COLUMNS:
        if c in df.columns:
            df[c] = df[c].astype(bool)
    return df


def compute_frequency(df):
    total = len(df)
    if total == 0:
        return {s: 0 for s in SKILL_COLUMNS}
    freq = {s: (df[s].sum() / total) * 100 for s in SKILL_COLUMNS if s in df.columns}
    return dict(sorted(freq.items(), key=lambda x: x[1], reverse=True))


raw_df = load_data()

st.sidebar.title("🔎 Filters")

exp_options = sorted(raw_df["experience_level"].dropna().unique().tolist()) if "experience_level" in raw_df.columns else []
selected_exp = st.sidebar.multiselect(
    "Experience level",
    options=exp_options,
    default=exp_options,
)

loc_search = st.sidebar.text_input("Location contains (optional)", "")

st.sidebar.markdown("---")
st.sidebar.caption("Filters apply to all tabs on this page.")

df = raw_df.copy()
if selected_exp:
    df = df[df["experience_level"].isin(selected_exp)]
if loc_search.strip():
    df = df[df["location"].str.contains(loc_search, case=False, na=False)]

freq = compute_frequency(df)
total_postings = len(df)
skills = list(freq.keys())

st.markdown(
    f"""
    <div class="hero">
        <h1>📊 Data Analyst Job Market Analyzer</h1>
        <p>Showing {total_postings} of {len(raw_df)} postings based on your filters.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if total_postings == 0:
    st.warning("No postings match your current filters. Try widening them in the sidebar.")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🏠 Overview", "📈 Market Demand", "🔗 Skill Combinations", "🎯 Your Skill Gap", "📄 Resume Analyzer"]
)

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("📄 Jobs (filtered)", total_postings)
    c2.metric("🛠 Skills Tracked", len(SKILL_COLUMNS))
    c3.metric("🔥 Top Skill", skills[0] if skills else "-")
    c4.metric("🎯 Role Focus", "Data Analyst")

    st.markdown("### How this project works")
    st.write(
        "1. **Collected** real job postings using the Adzuna job search API\n"
        "2. **Tagged** each posting with the skills it mentions, using keyword-based text analysis\n"
        "3. **Analyzed** patterns — demand, combinations, and seniority differences\n"
        "4. **Built this interactive tool**, including filters so you can explore subsets of the market"
    )

with tab2:
    st.subheader("What skills are employers actually asking for?")
    values = list(freq.values())
    fig = go.Figure(go.Bar(
        x=values[::-1], y=skills[::-1], orientation="h",
        marker=dict(color=values[::-1], colorscale=[[0, "#a29bfe"], [1, ACCENT]]),
        hovertemplate="%{y}: %{x:.1f}%<extra></extra>",
    ))
    fig.update_layout(
        height=460, margin=dict(l=10, r=10, t=10, b=10),
        xaxis_title="% of postings mentioning this skill",
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"),
    )
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.subheader("Which skills are asked for together?")
    st.caption("Darker cells = that pair of skills appears together more often in the filtered postings.")

    pair_counts = Counter()
    for _, row in df.iterrows():
        present = [s for s in skills if row.get(s, False)]
        for pair in combinations(sorted(present), 2):
            pair_counts[pair] += 1

    matrix = pd.DataFrame(0, index=skills, columns=skills)
    for (a, b), count in pair_counts.items():
        matrix.loc[a, b] = count
        matrix.loc[b, a] = count

    fig_heat = go.Figure(data=go.Heatmap(
        z=matrix.values,
        x=matrix.columns,
        y=matrix.index,
        colorscale=[[0, "#1E1E2E"], [1, ACCENT]],
        hovertemplate="%{y} + %{x}: %{z} postings<extra></extra>",
    ))
    fig_heat.update_layout(
        height=520, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"),
    )
    st.plotly_chart(fig_heat, use_container_width=True)

    if pair_counts:
        top_pair = pair_counts.most_common(1)[0]
        st.info(f"**Most common combination:** {top_pair[0][0]} + {top_pair[0][1]} ({top_pair[1]} postings)")

with tab4:
    st.subheader("See YOUR personal skill gap")

    my_skills = st.multiselect(
        "Select your current skills:", SKILL_COLUMNS, default=["SQL", "Excel"], key="my_skills_tab4",
    )

    if my_skills:
        total_market_weight = sum(freq.values()) or 1
        my_weight = sum(freq.get(s, 0) for s in my_skills)
        match = (my_weight / total_market_weight) * 100

        a, b = st.columns([3, 1])
        with a:
            st.markdown("**⭐ Market Match (weighted by real demand, filtered data)**")
            st.progress(min(match / 100, 1.0))
        with b:
            st.metric("Score", f"{match:.0f}%")

        if match >= 80:
            st.success("Excellent profile for this filtered segment.")
        elif match >= 60:
            st.info("Strong profile. A couple more high-demand tools would help.")
        elif match >= 40:
            st.warning("Good start — prioritize the skills below.")
        else:
            st.error("Focus on the top-ranked skills in the Market Demand tab first.")

        market_pct = [freq[s] for s in skills]
        have_pct = [freq[s] if s in my_skills else 0 for s in skills]

        fig2 = go.Figure()
        fig2.add_trace(go.Bar(y=skills, x=market_pct, orientation="h", name="Market demand", marker_color="#3d3d55"))
        fig2.add_trace(go.Bar(y=skills, x=have_pct, orientation="h", name="You have this", marker_color=GAP_COLOR))
        fig2.update_layout(
            barmode="overlay", height=460, margin=dict(l=10, r=10, t=10, b=10),
            xaxis_title="% of postings requiring this skill",
            plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        st.plotly_chart(fig2, use_container_width=True)

        missing = [s for s in skills if s not in my_skills]
        if missing:
            st.markdown("### 🚀 Suggested learning roadmap (highest-impact first)")
            for i, s in enumerate(missing[:4], 1):
                st.write(f"**Week {i}:** Learn **{s}** — appears in {freq[s]:.1f}% of these postings")
        else:
            st.success("You already have every skill tracked in this analysis! 🎉")
    else:
        st.info("Select at least one skill above to see your personalized gap chart.")

with tab5:
    st.subheader("📄 Resume Skill Matcher (ATS-style check)")
    st.markdown(
        "Upload your resume as a PDF. This scans your resume text the same way it scanned "
        "the job postings, and shows how well your resume's *wording* matches real market demand — "
        "similar to how an ATS (Applicant Tracking System) keyword-scans resumes."
    )

    uploaded = st.file_uploader("Upload your resume (PDF only)", type=["pdf"])

    if uploaded is not None:
        with st.spinner("Reading your resume..."):
            resume_text = extract_pdf_text(uploaded)

        if not resume_text.strip():
            st.error(
                "Couldn't extract any text from this PDF. This usually means the PDF is a "
                "scanned image rather than real text — try exporting your resume directly as "
                "a PDF from Word/Google Docs instead of scanning a printed copy."
            )
        else:
            detected = detect_skills_in_text(resume_text)
            found_skills = [s for s, present in detected.items() if present]
            missing_skills = [s for s in skills if s not in found_skills]

            total_market_weight = sum(freq.values()) or 1
            resume_weight = sum(freq.get(s, 0) for s in found_skills)
            ats_score = (resume_weight / total_market_weight) * 100

            c1, c2 = st.columns([3, 1])
            with c1:
                st.markdown("**⭐ Resume Match Score (weighted by market demand)**")
                st.progress(min(ats_score / 100, 1.0))
            with c2:
                st.metric("Score", f"{ats_score:.0f}%")

            colf, colm = st.columns(2)
            with colf:
                st.markdown("**✅ Skills found in your resume**")
                if found_skills:
                    for s in found_skills:
                        st.write(f"- {s} ({freq.get(s, 0):.1f}% market demand)")
                else:
                    st.write("No tracked skills detected.")
            with colm:
                st.markdown("**❌ High-demand skills NOT found**")
                high_value_missing = [s for s in missing_skills if freq.get(s, 0) > 10]
                if high_value_missing:
                    for s in high_value_missing:
                        st.write(f"- {s} ({freq.get(s, 0):.1f}% market demand)")
                else:
                    st.write("Your resume already covers the major high-demand skills!")

            st.markdown("---")
            st.caption(
                "⚠️ Note: this is a simple keyword scanner, not a real ATS system. Real ATS tools "
                "also weigh formatting, section structure, and job-specific requirements. Use this "
                "as a directional signal, not a definitive score — e.g. if you clearly know SQL "
                "but wrote 'structured query language' instead of 'SQL', it won't be detected."
            )
    else:
        st.info("Upload a PDF resume above to see your personalized match score.")

st.markdown("---")
st.caption("Built as a portfolio project analyzing real Data Analyst job market data. Source code on GitHub.")