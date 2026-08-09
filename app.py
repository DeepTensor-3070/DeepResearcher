import streamlit as st
from pipeline import run_research_pipeline

st.set_page_config(
    page_title="Multi-Agent Research System", page_icon="🔎", layout="wide"
)

st.title("🔎 Multi-Agent Research System")
st.caption(
    "Search → Scrape → Write → Critique, powered by your LangChain agent pipeline."
)

with st.sidebar:
    st.header("About")
    st.write(
        "This UI drives a 4-agent pipeline:\n\n"
        "1. **Search Agent** — finds recent, reliable sources\n"
        "2. **Reader Agent** — scrapes the most relevant page\n"
        "3. **Writer Agent** — drafts a report\n"
        "4. **Critic Agent** — reviews the report\n"
    )
    st.divider()
    if st.button("Clear results"):
        st.session_state.pop("result", None)
        st.rerun()

topic = st.text_input(
    "Research topic", placeholder="e.g. Agentic AI in credit risk assessment"
)
run_clicked = st.button("Run Pipeline", type="primary", disabled=not topic.strip())

if run_clicked and topic.strip():
    status_box = st.status("Starting pipeline...", expanded=True)
    try:
        status_box.write("Step 1 — Searching for recent articles...")
        status_box.update(label="Running multi-agent pipeline...", state="running")

        # NOTE: run_research_pipeline runs all 4 stages synchronously and
        # returns the full state dict. We can't get per-stage callbacks
        # without modifying pipeline.py, so we show a single spinner run.
        result = run_research_pipeline(topic.strip())

        st.session_state["result"] = result
        st.session_state["topic"] = topic.strip()

        status_box.update(label="Pipeline complete", state="complete", expanded=False)
    except Exception as e:
        status_box.update(label="Pipeline failed", state="error", expanded=True)
        st.error(f"Something went wrong: {e}")

if "result" in st.session_state:
    result = st.session_state["result"]
    st.divider()
    st.subheader(f"Results for: {st.session_state.get('topic', '')}")

    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["📄 Report", "🧐 Critic Feedback", "🔍 Search Results", "📰 Scraped Content"]
    )

    with tab_report:
        report = result.get("report", "")
        st.markdown(report if isinstance(report, str) else str(report))
        st.download_button(
            "Download report as .md",
            data=report if isinstance(report, str) else str(report),
            file_name="report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        feedback = result.get("feedback", "")
        st.markdown(feedback if isinstance(feedback, str) else str(feedback))

    with tab_search:
        st.text(result.get("search_result", ""))

    with tab_scraped:
        st.text(result.get("scraped_content", ""))
