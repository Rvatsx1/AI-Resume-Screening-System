"""
HireIQ — AI Resume Screening Dashboard
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from PyPDF2 import PdfReader
from ai_engine import evaluate_resume

# ── Page Config ───────────────────────────────────────────────────────
st.set_page_config(page_title="HireIQ", page_icon="H", layout="wide", initial_sidebar_state="expanded")

# ── Design System CSS ─────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg-primary:    #FFFFFF;
    --bg-secondary:  #F8F9FB;
    --bg-card:       #FFFFFF;
    --border:        #E2E5EB;
    --border-light:  #EEF0F4;
    --text-primary:  #111318;
    --text-secondary:#5A6070;
    --text-muted:    #8A90A0;
    --accent:        #2563EB;
    --accent-hover:  #1D4FD7;
    --green:         #16A34A;
    --green-bg:      #F0FDF4;
    --green-border:  #BBF7D0;
    --blue:          #2563EB;
    --blue-bg:       #EFF6FF;
    --blue-border:   #BFDBFE;
    --amber:         #D97706;
    --amber-bg:      #FFFBEB;
    --amber-border:  #FDE68A;
    --orange:        #EA580C;
    --orange-bg:     #FFF7ED;
    --orange-border: #FED7AA;
    --red:           #DC2626;
    --red-bg:        #FEF2F2;
    --red-border:    #FECACA;
}

/* ── Base ───────────────────────────────────── */
html, body, .main, [data-testid="stAppViewContainer"] {
    background: var(--bg-secondary) !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    color: var(--text-primary);
}
[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-primary) !important; }

/* ── Typography ─────────────────────────────── */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
}

/* ── Header bar ─────────────────────────────── */
.hdr {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 28px 32px;
    margin-bottom: 24px;
}
.hdr-title {
    font-size: 22px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.3px;
}
.hdr-sub {
    font-size: 13.5px;
    color: var(--text-secondary);
    margin: 4px 0 0;
    line-height: 1.5;
}

/* ── Stat cards ─────────────────────────────── */
.stat {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 20px 22px;
}
.stat-label {
    font-size: 11.5px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    color: var(--text-muted);
    margin-bottom: 6px;
}
.stat-value {
    font-size: 28px;
    font-weight: 700;
    color: var(--text-primary);
    line-height: 1.1;
}
.stat-note {
    font-size: 12px;
    color: var(--text-muted);
    margin-top: 4px;
}

/* ── Candidate card ─────────────────────────── */
.ccard {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 24px 28px;
    margin-bottom: 16px;
    transition: box-shadow 0.15s ease;
}
.ccard:hover { box-shadow: 0 2px 12px rgba(0,0,0,0.06); }

.ccard-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 20px;
    gap: 16px;
}
.ccard-info { flex: 1; }
.ccard-rank {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--text-muted);
}
.ccard-name {
    font-size: 17px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 3px 0 2px;
}
.ccard-file {
    font-size: 12px;
    color: var(--text-muted);
}
.ccard-right {
    display: flex;
    align-items: center;
    gap: 14px;
    flex-shrink: 0;
}

/* ── Score circle ───────────────────────────── */
.score-circle {
    width: 56px;
    height: 56px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 700;
    color: white;
}

/* ── Verdict badge ──────────────────────────── */
.verdict {
    display: inline-block;
    padding: 5px 14px;
    border-radius: 6px;
    font-size: 12px;
    font-weight: 600;
    letter-spacing: 0.2px;
    white-space: nowrap;
}
.v-strong   { background: var(--green-bg);  color: var(--green);  border: 1px solid var(--green-border); }
.v-good     { background: var(--blue-bg);   color: var(--blue);   border: 1px solid var(--blue-border); }
.v-moderate { background: var(--amber-bg);  color: var(--amber);  border: 1px solid var(--amber-border); }
.v-weak     { background: var(--orange-bg); color: var(--orange); border: 1px solid var(--orange-border); }
.v-poor     { background: var(--red-bg);    color: var(--red);    border: 1px solid var(--red-border); }

/* ── Section titles ─────────────────────────── */
.sec-title {
    font-size: 15px;
    font-weight: 700;
    color: var(--text-primary);
    margin: 28px 0 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border);
}

/* ── Ranking table ──────────────────────────── */
.rtable {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
}
.rtable thead th {
    text-align: left;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.7px;
    color: var(--text-muted);
    padding: 10px 14px;
    border-bottom: 2px solid var(--border);
}
.rtable tbody td {
    padding: 12px 14px;
    border-bottom: 1px solid var(--border-light);
    color: var(--text-primary);
    vertical-align: middle;
}
.rtable tbody tr:last-child td { border-bottom: none; }
.rtable tbody tr:hover td { background: var(--bg-secondary); }

/* ── Decision rows ──────────────────────────── */
.decision-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 18px;
    border-radius: 8px;
    margin-bottom: 8px;
    font-size: 13.5px;
    font-weight: 500;
}
.d-strong   { background: var(--green-bg);  border: 1px solid var(--green-border);  color: var(--green); }
.d-good     { background: var(--blue-bg);   border: 1px solid var(--blue-border);   color: var(--blue); }
.d-moderate { background: var(--amber-bg);  border: 1px solid var(--amber-border);  color: var(--amber); }
.d-weak     { background: var(--orange-bg); border: 1px solid var(--orange-border); color: var(--orange); }
.d-poor     { background: var(--red-bg);    border: 1px solid var(--red-border);    color: var(--red); }
.d-action { font-weight: 700; }

/* ── Button override ────────────────────────── */
.stButton>button {
    background: var(--accent) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    height: 3em;
    font-size: 14px !important;
    font-weight: 600 !important;
    letter-spacing: 0.2px;
    transition: background 0.15s ease;
}
.stButton>button:hover { background: var(--accent-hover) !important; }

/* ── Input overrides ────────────────────────── */
.stTextArea textarea {
    border-radius: 8px !important;
    border: 1px solid var(--border) !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 13px !important;
}
.stTextArea textarea:focus { border-color: var(--accent) !important; box-shadow: 0 0 0 2px rgba(37,99,235,0.12) !important; }
div[data-testid="stFileUploader"] > div { border-radius: 8px !important; }

/* ── Hide default Streamlit chrome ──────────── */
#MainMenu, header[data-testid="stHeader"], footer { display: none !important; }
.block-container { padding-top: 2rem !important; max-width: 1100px; }
</style>
""", unsafe_allow_html=True)


# ── Helpers ────────────────────────────────────────────────────────────

def extract_text_from_pdf(file) -> str:
    reader = PdfReader(file)
    return " ".join(page.extract_text() or "" for page in reader.pages)


def score_color(s: float) -> str:
    if s >= 78: return "var(--green)"
    if s >= 60: return "var(--blue)"
    if s >= 45: return "var(--amber)"
    if s >= 30: return "var(--orange)"
    return "var(--red)"


def score_hex(s: float) -> str:
    if s >= 78: return "#16A34A"
    if s >= 60: return "#2563EB"
    if s >= 45: return "#D97706"
    if s >= 30: return "#EA580C"
    return "#DC2626"


def verdict_cls(tier: str) -> str:
    return f"v-{tier}"


def decision_cls(tier: str) -> str:
    return f"d-{tier}"


DECISION_TEXT = {
    "strong": "Advance to Interview",
    "good": "Consider for Interview",
    "moderate": "Manual Review Needed",
    "weak": "Below Threshold",
    "poor": "Not Recommended",
}


def build_radar(bd: dict, clr: str) -> go.Figure:
    """Small radar chart for the four scoring signals."""
    labels = ["Skills", "Experience", "Education", "Depth"]
    values = [bd["skills"]["score"], bd["experience"]["score"], bd["education"]["score"], bd["depth"]["score"]]
    values_closed = values + [values[0]]
    labels_closed = labels + [labels[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed, theta=labels_closed,
        fill='toself',
        fillcolor=clr.replace(")", ",0.12)").replace("rgb", "rgba") if "rgb" in clr else f"rgba({int(clr[1:3],16)},{int(clr[3:5],16)},{int(clr[5:7],16)},0.12)",
        line=dict(color=clr, width=2),
        marker=dict(size=5, color=clr),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100], showticklabels=False, gridcolor="#E2E5EB", linecolor="#E2E5EB"),
            angularaxis=dict(gridcolor="#E2E5EB", linecolor="#E2E5EB", tickfont=dict(size=11, color="#5A6070", family="Inter")),
        ),
        showlegend=False,
        margin=dict(l=40, r=40, t=20, b=20),
        height=220,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
    )
    return fig


# ── Sidebar ────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### HireIQ")
    st.caption("AI-Powered Resume Screening")
    st.divider()
    st.markdown("**How to use**")
    st.markdown(
        "1. Paste the job description\n"
        "2. Upload up to 10 resumes (PDF)\n"
        "3. Click **Run Screening**"
    )
    st.divider()
    st.markdown("**Scoring Model**")
    st.markdown(
        "Skill Match — 50%  \n"
        "Experience — 20%  \n"
        "Education — 10%  \n"
        "Keyword Depth — 20%"
    )
    st.divider()
    st.caption("Candidates are ranked by weighted composite score across all four signals.")


# ── Header ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hdr">
    <div class="hdr-title">HireIQ</div>
    <div class="hdr-sub">
        Paste a job description and upload candidate resumes to generate a ranked screening report.
    </div>
</div>
""", unsafe_allow_html=True)

# ── Input Section ──────────────────────────────────────────────────────
col_jd, col_up = st.columns([1, 1], gap="large")

with col_jd:
    st.markdown("##### Job Description")
    jd = st.text_area(
        "Paste the full job description",
        height=230,
        placeholder="Paste the complete job description including required skills, experience level, and qualifications...",
        label_visibility="collapsed",
    )

with col_up:
    st.markdown("##### Resumes")
    uploaded_files = st.file_uploader(
        "Upload PDF resumes (max 10)",
        type=["pdf"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    if uploaded_files:
        n = len(uploaded_files)
        st.caption(f"{n} file{'s' if n != 1 else ''} uploaded")

st.markdown("")
run = st.button("Run Screening", use_container_width=True)


# ── Processing ─────────────────────────────────────────────────────────
if run:
    if not jd.strip():
        st.error("Please paste a job description.")
        st.stop()
    if not uploaded_files:
        st.error("Please upload at least one resume.")
        st.stop()
    if len(uploaded_files) > 10:
        st.warning("Only the first 10 files will be processed.")
        uploaded_files = uploaded_files[:10]

    results = []
    progress = st.progress(0, text="Initializing screening...")

    for idx, file in enumerate(uploaded_files):
        progress.progress(
            (idx + 1) / len(uploaded_files),
            text=f"Analysing {file.name}  ({idx+1}/{len(uploaded_files)})",
        )
        resume_text = extract_text_from_pdf(file)
        data = evaluate_resume(resume_text, jd)
        data["name"] = file.name.replace(".pdf", "").replace("_", " ").replace("-", " ").title()
        data["file"] = file.name
        results.append(data)

    progress.empty()

    results.sort(key=lambda r: r["score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1

    # ── Overview Stats ─────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Screening Overview</div>', unsafe_allow_html=True)

    top = results[0]
    avg = sum(r["score"] for r in results) / len(results)
    rec_count = sum(1 for r in results if r["tier"] in ("strong", "good"))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""<div class="stat">
            <div class="stat-label">Candidates</div>
            <div class="stat-value">{len(results)}</div>
            <div class="stat-note">screened</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="stat">
            <div class="stat-label">Top Score</div>
            <div class="stat-value" style="color:{score_hex(top['score'])}">{top['score']:.0f}%</div>
            <div class="stat-note">{top['name']}</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="stat">
            <div class="stat-label">Average Score</div>
            <div class="stat-value">{avg:.0f}%</div>
            <div class="stat-note">across all candidates</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""<div class="stat">
            <div class="stat-label">Recommended</div>
            <div class="stat-value" style="color:{score_hex(80)}">{rec_count}</div>
            <div class="stat-note">strong or good fit</div>
        </div>""", unsafe_allow_html=True)

    # ── Candidate Cards ────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Candidate Analysis</div>', unsafe_allow_html=True)

    for r in results:
        bd = r["breakdown"]
        clr = score_hex(r["score"])

        # ── Card header (HTML) ──
        st.markdown(f"""
        <div class="ccard">
            <div class="ccard-top">
                <div class="ccard-info">
                    <div class="ccard-rank">Rank {r['rank']}</div>
                    <div class="ccard-name">{r['name']}</div>
                    <div class="ccard-file">{r['file']}</div>
                </div>
                <div class="ccard-right">
                    <span class="verdict {verdict_cls(r['tier'])}">{r['recommendation']}</span>
                    <div class="score-circle" style="background:{clr};">{r['score']:.0f}</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Radar chart + native progress bars side by side ──
        col_radar, col_bars = st.columns([1, 2], gap="medium")

        with col_radar:
            fig = build_radar(bd, clr)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        with col_bars:
            skills_val = bd["skills"]["score"]
            exp_val = bd["experience"]["score"]
            edu_val = bd["education"]["score"]
            depth_val = bd["depth"]["score"]

            st.caption("SKILLS MATCH  —  50% weight")
            st.progress(skills_val / 100)

            st.caption("EXPERIENCE  —  20% weight")
            st.progress(exp_val / 100)

            st.caption("EDUCATION  —  10% weight")
            st.progress(edu_val / 100)

            st.caption("KEYWORD DEPTH  —  20% weight")
            st.progress(depth_val / 100)

        st.markdown("")

    # ── Ranking Table ──────────────────────────────────────────────────
    st.markdown('<div class="sec-title">Ranking Summary</div>', unsafe_allow_html=True)

    rows = ""
    for r in results:
        clr = score_hex(r["score"])
        exp_r = r["experience"].get("resume_years")
        rows += f"""<tr>
            <td style="font-weight:700;color:{clr};">{r['rank']}</td>
            <td style="font-weight:600;">{r['name']}</td>
            <td><span class="verdict {verdict_cls(r['tier'])}" style="font-size:11px;">{r['recommendation']}</span></td>
            <td style="font-weight:700;color:{clr};">{r['score']:.0f}%</td>
            <td>{f'{exp_r} yrs' if exp_r else '—'}</td>
            <td>{r['education']['resume_edu']}</td>
            <td style="font-size:12px;color:var(--text-secondary);">{', '.join(r['strengths'][:4]) or '—'}</td>
        </tr>"""

    st.markdown(f"""<table class="rtable">
        <thead><tr>
            <th>#</th><th>Candidate</th><th>Verdict</th><th>Score</th>
            <th>Experience</th><th>Education</th><th>Top Skills</th>
        </tr></thead>
        <tbody>{rows}</tbody>
    </table>""", unsafe_allow_html=True)

    # ── Decision Summary ───────────────────────────────────────────────
    st.markdown('<div class="sec-title">Hiring Decision</div>', unsafe_allow_html=True)

    for r in results:
        action = DECISION_TEXT.get(r["tier"], "Review")
        st.markdown(f"""<div class="decision-row {decision_cls(r['tier'])}">
            <span>#{r['rank']}  {r['name']}</span>
            <span class="d-action">{action}</span>
        </div>""", unsafe_allow_html=True)

    # ── CSV Export ─────────────────────────────────────────────────────
    st.markdown("")
    df_export = pd.DataFrame([{
        "Rank": r["rank"],
        "Candidate": r["name"],
        "File": r["file"],
        "Score": r["score"],
        "Recommendation": r["recommendation"],
        "Skills Score": r["breakdown"]["skills"]["score"],
        "Experience Score": r["breakdown"]["experience"]["score"],
        "Education Score": r["breakdown"]["education"]["score"],
        "Depth Score": r["breakdown"]["depth"]["score"],
        "Experience (Years)": r["experience"].get("resume_years", ""),
        "Education Level": r["education"]["resume_edu"],
        "Matched Skills": ", ".join(r["strengths"]),
        "Skill Gaps": ", ".join(r["gaps"]),
    } for r in results])

    st.download_button(
        "Download Report (CSV)",
        df_export.to_csv(index=False).encode("utf-8"),
        file_name="hireiq_screening_report.csv",
        mime="text/csv",
        use_container_width=True,
    )