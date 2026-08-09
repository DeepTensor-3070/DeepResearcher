"""
DeepResearcher — Multi-Agent AI Research System
Premium Streamlit frontend around the existing pipeline.py / agents.py / tools.py.
Backend logic is untouched — this file only handles presentation, state and execution status.
"""

import re
import time
import streamlit as st

from pipeline import run_research_pipeline

# --------------------------------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------------------------------

st.set_page_config(
    page_title="DeepResearcher · Multi-Agent AI Research System",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------
# DESIGN TOKENS
# --------------------------------------------------------------------------
# Color   bg #0A0B0F · surface #14161D · surface-2 #1B1E27
#         border rgba(255,255,255,.08) · text #E6E8EE · text-dim #8B90A0
#         accent-blue #5B8CFF · accent-violet #9B7BFF
#         success #3DDC97 · warn #F5A623 · error #FF6B6B
# Type    display: Space Grotesk · body: Inter · mono: JetBrains Mono

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  --bg: #0A0B0F;
  --surface: #14161D;
  --surface-2: #1B1E27;
  --border: rgba(255,255,255,0.08);
  --border-strong: rgba(255,255,255,0.14);
  --text: #E6E8EE;
  --text-dim: #8B90A0;
  --text-faint: #565B6B;
  --blue: #5B8CFF;
  --violet: #9B7BFF;
  --success: #3DDC97;
  --warn: #F5A623;
  --error: #FF6B6B;
}

html, body, [class*="css"]  { font-family: 'Inter', sans-serif; }

.stApp {
  background:
    radial-gradient(ellipse 900px 500px at 15% -5%, rgba(91,140,255,0.10), transparent 60%),
    radial-gradient(ellipse 900px 500px at 90% 10%, rgba(155,123,255,0.08), transparent 60%),
    var(--bg);
  color: var(--text);
}

#MainMenu, footer, header[data-testid="stHeader"] { background: transparent; }

/* ---------- generic ---------- */
.eyebrow {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.68rem;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--text-faint);
}

.rf-card {
  background: linear-gradient(180deg, var(--surface), var(--surface-2));
  border: 1px solid var(--border);
  border-radius: 14px;
  padding: 1.4rem 1.6rem;
}

.rf-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--border-strong), transparent);
  margin: 2.2rem 0;
  border: none;
}

/* ---------- header ---------- */
.rf-header { text-align: center; padding: 2.2rem 0 1.2rem 0; }
.rf-logo-badge {
  display: inline-flex; align-items: center; gap: 0.5rem;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.68rem; letter-spacing: 0.16em;
  color: var(--blue);
  background: rgba(91,140,255,0.08);
  border: 1px solid rgba(91,140,255,0.25);
  padding: 0.28rem 0.8rem;
  border-radius: 100px;
  margin-bottom: 1.1rem;
}
.rf-title {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 3rem;
  letter-spacing: -0.02em;
  margin: 0;
  background: linear-gradient(135deg, #FFFFFF 30%, var(--blue) 75%, var(--violet) 100%);
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}
.rf-subtitle {
  font-size: 1.02rem;
  color: var(--text-dim);
  margin-top: 0.6rem;
  font-weight: 400;
}

/* ---------- research input ---------- */
.rf-input-title {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  font-size: 1.3rem;
  margin-bottom: 0.9rem;
}
.stTextArea textarea {
  background: var(--surface-2) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  color: var(--text) !important;
  font-size: 1rem !important;
}
.stTextArea textarea:focus {
  border-color: var(--blue) !important;
  box-shadow: 0 0 0 1px var(--blue) !important;
}
div.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--blue), var(--violet));
  border: none;
  border-radius: 10px;
  font-weight: 600;
  padding: 0.6rem 1.6rem;
  color: white;
  transition: filter 0.15s ease, transform 0.15s ease;
}
div.stButton > button[kind="primary"]:hover { filter: brightness(1.12); transform: translateY(-1px); }

.rf-powered {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  color: var(--text-faint);
  margin-top: 0.9rem;
  letter-spacing: 0.02em;
}

/* ---------- agent pipeline ---------- */
.rf-stage {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1rem 1.1rem;
  position: relative;
  height: 100%;
}
.rf-stage.running { border-color: rgba(91,140,255,0.45); box-shadow: 0 0 0 1px rgba(91,140,255,0.15); }
.rf-stage.done { border-color: rgba(61,220,151,0.35); }
.rf-stage.failed { border-color: rgba(255,107,107,0.4); }

.rf-stage-num {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  color: var(--text-faint);
  letter-spacing: 0.05em;
}
.rf-stage-name {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  font-size: 0.92rem;
  margin: 0.25rem 0 0.15rem 0;
}
.rf-stage-desc { font-size: 0.78rem; color: var(--text-dim); margin-bottom: 0.6rem; }

.rf-status { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; letter-spacing: 0.04em; }
.rf-status.waiting { color: var(--text-faint); }
.rf-status.running { color: var(--blue); }
.rf-status.done { color: var(--success); }
.rf-status.failed { color: var(--error); }

/* ---------- source cards ---------- */
.rf-source {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1rem 1.2rem;
  height: 100%;
}
.rf-source-num {
  font-family: 'JetBrains Mono', monospace;
  color: var(--violet);
  font-size: 0.75rem;
}
.rf-source-title {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  font-size: 1rem;
  margin: 0.35rem 0 0.2rem 0;
}
.rf-source-url {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.72rem;
  color: var(--blue);
  word-break: break-all;
}
.rf-source-snippet { font-size: 0.85rem; color: var(--text-dim); margin-top: 0.5rem; line-height: 1.5; }

/* ---------- deep reading ---------- */
.rf-reader-label {
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.7rem;
  color: var(--violet);
  letter-spacing: 0.08em;
  text-transform: uppercase;
  margin-bottom: 0.6rem;
}
.rf-reader-box {
  max-height: 340px;
  overflow-y: auto;
  font-size: 0.88rem;
  line-height: 1.65;
  color: var(--text-dim);
  padding-right: 0.5rem;
}

/* ---------- report ---------- */
.rf-report-box {
  background: linear-gradient(180deg, var(--surface), var(--surface-2));
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 2.2rem 2.6rem;
  line-height: 1.75;
}
.rf-report-box h1 { font-family: 'Space Grotesk', sans-serif; font-size: 1.5rem; }
.rf-report-box h2 { font-family: 'Space Grotesk', sans-serif; font-size: 1.15rem; color: var(--blue); }
.rf-report-box p, .rf-report-box li { color: #CFD2DC; }

/* ---------- critic ---------- */
.rf-score-num {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 700;
  font-size: 3.4rem;
  background: linear-gradient(135deg, var(--success), var(--blue));
  -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.rf-score-label { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--text-faint); letter-spacing: 0.1em; }
.rf-verdict {
  font-style: italic;
  color: var(--text-dim);
  border-left: 2px solid var(--violet);
  padding-left: 1rem;
  margin-top: 0.6rem;
}
.rf-strength { color: var(--success); font-size: 0.88rem; margin-bottom: 0.35rem; }
.rf-improve { color: var(--warn); font-size: 0.88rem; margin-bottom: 0.35rem; }

/* ---------- sidebar ---------- */
section[data-testid="stSidebar"] { background: #0C0D12; border-right: 1px solid var(--border); }
.rf-sb-logo { display:flex; align-items:center; gap:0.6rem; margin-bottom: 1.6rem; }
.rf-sb-logo-mark {
  width: 34px; height: 34px; border-radius: 9px;
  background: linear-gradient(135deg, var(--blue), var(--violet));
  display:flex; align-items:center; justify-content:center;
  font-family: 'Space Grotesk', sans-serif; font-weight:700; color:white; font-size: 0.85rem;
}
.rf-sb-name { font-family: 'Space Grotesk', sans-serif; font-weight: 600; font-size: 1rem; }
.rf-sb-section-label {
  font-family: 'JetBrains Mono', monospace; font-size: 0.65rem; letter-spacing: 0.14em;
  color: var(--text-faint); margin: 1.3rem 0 0.5rem 0;
}
.rf-sb-item { font-size: 0.88rem; color: var(--text-dim); padding: 0.35rem 0; }
.rf-sb-kv { display:flex; justify-content: space-between; font-size: 0.8rem; padding: 0.28rem 0; }
.rf-sb-kv span:first-child { color: var(--text-faint); }
.rf-sb-kv span:last-child { color: var(--text); font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; }
.rf-sb-footer { font-size: 0.72rem; color: var(--text-faint); margin-top: 2rem; font-style: italic; }

/* ---------- footer ---------- */
.rf-footer {
  text-align: center;
  padding: 2.5rem 0 1.5rem 0;
  color: var(--text-faint);
  font-size: 0.82rem;
}
.rf-footer a { color: var(--text-dim); text-decoration: none; }
.rf-footer a:hover { color: var(--blue); }

.rf-section-title {
  font-family: 'Space Grotesk', sans-serif;
  font-weight: 600;
  font-size: 1.4rem;
  margin-bottom: 0.3rem;
}
.rf-section-sub { color: var(--text-dim); font-size: 0.88rem; margin-bottom: 1.4rem; }
</style>
"""

st.markdown(CSS, unsafe_allow_html=True)

# --------------------------------------------------------------------------
# SESSION STATE
# --------------------------------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None
if "topic" not in st.session_state:
    st.session_state.topic = ""
if "stage_status" not in st.session_state:
    st.session_state.stage_status = [
        "waiting"
    ] * 5  # search, reader, writer, critic, final

STAGES = [
    ("01", "RESEARCH AGENT", "Tavily Web Search"),
    ("02", "READER AGENT", "BeautifulSoup Scraper"),
    ("03", "WRITER", "LCEL / Runnable Pipeline"),
    ("04", "CRITIC", "Research Evaluation"),
    ("05", "FINAL REPORT", "Synthesized Research"),
]

STATUS_GLYPH = {"waiting": "○", "running": "◉", "done": "✓", "failed": "✕"}

# --------------------------------------------------------------------------
# PARSING HELPERS (presentation-only — do not touch backend)
# --------------------------------------------------------------------------


def parse_sources(search_result: str):
    """Parse the '-----' separated Title/URL/Snippet blocks from web_search tool output."""
    if not search_result:
        return []
    blocks = [b.strip() for b in search_result.split("-----") if b.strip()]
    sources = []
    for b in blocks:
        title = re.search(r"Title:\s*(.+)", b)
        url = re.search(r"URL:\s*(.+)", b)
        snippet = re.search(r"Snippet:\s*(.+)", b, re.DOTALL)
        sources.append(
            {
                "title": title.group(1).strip() if title else "Untitled source",
                "url": url.group(1).strip() if url else "",
                "snippet": (snippet.group(1).strip()[:220] + "…") if snippet else "",
            }
        )
    return sources


def parse_critic(feedback: str):
    """Extract score, strengths, improvements and verdict from the critic_chain output."""
    if not feedback:
        return {"score": None, "strengths": [], "improvements": [], "verdict": ""}

    score_match = re.search(r"Score:\s*([\d.]+)\s*/\s*10", feedback)
    score = score_match.group(1) if score_match else None

    strengths_block = re.search(
        r"Strengths:\s*(.*?)(?:Areas to Improve:|$)", feedback, re.DOTALL
    )
    strengths = (
        re.findall(r"-\s*(.+)", strengths_block.group(1)) if strengths_block else []
    )

    improve_block = re.search(
        r"Areas to Improve:\s*(.*?)(?:One line verdict:|$)", feedback, re.DOTALL
    )
    improvements = (
        re.findall(r"-\s*(.+)", improve_block.group(1)) if improve_block else []
    )

    verdict_match = re.search(r"One line verdict:\s*(.+)", feedback, re.DOTALL)
    verdict = verdict_match.group(1).strip() if verdict_match else ""

    return {
        "score": score,
        "strengths": strengths,
        "improvements": improvements,
        "verdict": verdict,
    }


# --------------------------------------------------------------------------
# RENDER HELPERS
# --------------------------------------------------------------------------


def render_header():
    st.markdown(
        """
        <div class="rf-header">
            <div class="rf-logo-badge">◆ LEARNING PROJECT</div>
            <div class="rf-title">RESEARCHFORGE</div>
            <div class="rf-subtitle">Explore how AI agents search, read, synthesize and critique information.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_research_input():
    st.markdown('<div class="rf-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-input-title">What do you want to research?</div>',
        unsafe_allow_html=True,
    )

    topic = st.text_area(
        label="topic",
        label_visibility="collapsed",
        placeholder="e.g. Impact of Agentic AI on software development",
        height=90,
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        start = st.button("Start Research →", type="primary", use_container_width=True)

    st.markdown(
        '<div class="rf-powered">Powered by Groq · Tavily · LangChain · BeautifulSoup</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)
    return topic, start


def render_agent_pipeline(status_list):
    cols = st.columns(5)
    for i, (num, name, desc) in enumerate(STAGES):
        status = status_list[i]
        with cols[i]:
            st.markdown(
                f"""
                <div class="rf-stage {status}">
                    <div class="rf-stage-num">{num}</div>
                    <div class="rf-stage-name">{name}</div>
                    <div class="rf-stage-desc">{desc}</div>
                    <div class="rf-status {status}">{STATUS_GLYPH[status]} {status.capitalize()}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def render_source_card(num, source):
    st.markdown(
        f"""
        <div class="rf-source">
            <div class="rf-source-num">{num:02d}</div>
            <div class="rf-source-title">{source['title']}</div>
            <div class="rf-source-url">{source['url']}</div>
            <div class="rf-source-snippet">{source['snippet']}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if source["url"]:
        st.link_button("Open Source ↗", source["url"], use_container_width=False)


def render_deep_reading(scraped_content: str):
    st.markdown('<div class="rf-card">', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-reader-label">Reader Agent</div>', unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="rf-reader-box">{scraped_content}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)


def render_report(report: str):
    st.markdown('<div class="rf-report-box">', unsafe_allow_html=True)
    st.markdown(report, unsafe_allow_html=False)
    st.markdown("</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1, 1])
    with c1:
        st.download_button(
            "↓ Download Report",
            data=report,
            file_name="research_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with c2:
        st.code(report, language="markdown")


def render_critic(feedback: str):
    parsed = parse_critic(feedback)
    st.markdown('<div class="rf-card">', unsafe_allow_html=True)
    col1, col2 = st.columns([1, 2])
    with col1:
        st.markdown(
            '<div class="rf-score-label">QUALITY SCORE</div>', unsafe_allow_html=True
        )
        score_display = f"{parsed['score']} / 10" if parsed["score"] else "—"
        st.markdown(
            f'<div class="rf-score-num">{score_display}</div>', unsafe_allow_html=True
        )
        if parsed["verdict"]:
            st.markdown(
                f'<div class="rf-verdict">"{parsed["verdict"]}"</div>',
                unsafe_allow_html=True,
            )

    with col2:
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("**Strengths**")
            for s in parsed["strengths"]:
                st.markdown(
                    f'<div class="rf-strength">✓ {s}</div>', unsafe_allow_html=True
                )
        with sc2:
            st.markdown("**Areas to Improve**")
            for a in parsed["improvements"]:
                st.markdown(
                    f'<div class="rf-improve">• {a}</div>', unsafe_allow_html=True
                )
    st.markdown("</div>", unsafe_allow_html=True)


def render_sidebar():
    with st.sidebar:
        st.markdown(
            """
            <div class="rf-sb-logo">
                <div class="rf-sb-logo-mark">RF</div>
                <div class="rf-sb-name">RESEARCHFORGE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="rf-sb-section-label">NAVIGATION</div>', unsafe_allow_html=True
        )
        for item in ["Research", "Sources", "Report", "Evaluation"]:
            st.markdown(f'<div class="rf-sb-item">{item}</div>', unsafe_allow_html=True)

        st.markdown(
            '<div class="rf-sb-section-label">SYSTEM</div>', unsafe_allow_html=True
        )
        system_info = [
            ("Model", "Llama 3.3 70B"),
            ("LLM Provider", "Groq"),
            ("Search", "Tavily"),
            ("Scraper", "BeautifulSoup"),
            ("Framework", "LangChain"),
        ]
        for k, v in system_info:
            st.markdown(
                f'<div class="rf-sb-kv"><span>{k}</span><span>{v}</span></div>',
                unsafe_allow_html=True,
            )

        if st.session_state.result:
            if st.button("Clear results", use_container_width=True):
                st.session_state.result = None
                st.session_state.topic = ""
                st.session_state.stage_status = ["waiting"] * 5
                st.rerun()

        st.markdown(
            '<div class="rf-sb-footer">Built for learning Agentic AI</div>',
            unsafe_allow_html=True,
        )


def render_footer():
    st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="rf-footer">
            <strong>ResearchForge</strong> — Learning Agentic AI · Multi-Agent Systems · LLM Engineering
            &nbsp;·&nbsp; <a href="https://github.com" target="_blank">GitHub ↗</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


# --------------------------------------------------------------------------
# MAIN LAYOUT
# --------------------------------------------------------------------------

render_sidebar()
render_header()

col_l, col_c, col_r = st.columns([1, 3, 1])
with col_c:
    topic, start_clicked = render_research_input()

if start_clicked:
    if not topic or not topic.strip():
        st.warning("Enter a research topic before starting.")
    else:
        st.session_state.topic = topic.strip()
        st.session_state.stage_status = ["waiting"] * 5

        st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="rf-section-title">Agent Workflow</div>', unsafe_allow_html=True
        )
        st.markdown(
            '<div class="rf-section-sub">Live execution status across the research pipeline.</div>',
            unsafe_allow_html=True,
        )

        pipeline_slot = st.empty()

        def set_status(idx, status):
            st.session_state.stage_status[idx] = status
            with pipeline_slot.container():
                render_agent_pipeline(st.session_state.stage_status)

        # Stage 1 & 2 (search + reader) run inside run_research_pipeline as one call —
        # the backend is not modified, so we mark them running together, then completed
        # together once the single call returns. Stages 3–5 are marked immediately after,
        # since writer_chain and critic_chain also execute inside that same function call.
        set_status(0, "running")
        set_status(1, "running")

        try:
            with st.spinner("Agents are researching, writing and reviewing…"):
                result = run_research_pipeline(st.session_state.topic)

            set_status(0, "done")
            set_status(1, "done")
            set_status(2, "done")
            set_status(3, "done")
            set_status(4, "done")

            st.session_state.result = result

        except Exception as e:
            for i in range(5):
                if st.session_state.stage_status[i] == "running":
                    set_status(i, "failed")
            st.error(f"Pipeline failed: {e}")

if st.session_state.result:
    result = st.session_state.result
    sources = parse_sources(result.get("search_result", ""))

    st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-section-title">Research Sources</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="rf-section-sub">Pages retrieved by the Research Agent via Tavily.</div>',
        unsafe_allow_html=True,
    )

    if sources:
        cols = st.columns(2)
        for i, src in enumerate(sources):
            with cols[i % 2]:
                render_source_card(i + 1, src)
                st.write("")
    else:
        st.info("No structured sources parsed from the search result.")
        with st.expander("Raw search result"):
            st.text(result.get("search_result", ""))

    st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-section-title">Deep Reading</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="rf-section-sub">Full text extracted by the Reader Agent from the most relevant source.</div>',
        unsafe_allow_html=True,
    )
    render_deep_reading(result.get("scraped_content", ""))

    st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-section-title">Research Report</div>', unsafe_allow_html=True
    )
    st.markdown(
        '<div class="rf-section-sub">Synthesized by the Writer chain from all gathered research.</div>',
        unsafe_allow_html=True,
    )
    render_report(result.get("report", ""))

    st.markdown('<div class="rf-divider"></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="rf-section-title">Research Quality Review</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="rf-section-sub">Independent evaluation by the Critic chain.</div>',
        unsafe_allow_html=True,
    )
    render_critic(result.get("feedback", ""))

render_footer()
