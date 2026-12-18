"""Interactive Streamlit web app for the Biomedical Research Assistant."""

from pathlib import Path
from typing import Any

import requests
import streamlit as st

from src.fetch_abstracts import ABSTRACTS_RAW_PATH, fetch_abstract_papers
from src.rag_assistant import (
    BiomedicalRAGAssistant,
    CONFIDENCE_THRESHOLD,
    DEFAULT_TOP_K,
    build_chunk_corpus,
    load_abstracts,
)

FIGURES_DIR = Path("docs/figures")
EXAMPLE_QUESTIONS = (
    "What role do tau pathology or biomarkers play in Alzheimer's disease?",
    "How are clinical trials or drug repurposing being used to treat Alzheimer's?",
    "How do solar panels convert sunlight into electricity?",
)


@st.cache_resource(show_spinner="Loading Alzheimer's literature index...")
def load_rag_engine() -> tuple[BiomedicalRAGAssistant, int, int, str]:
    """Load abstracts from local cache (or live Europe PMC) and build the RAG index once.

    Using `@st.cache_resource` keeps the TF-IDF matrix in memory across user interactions
    so every question is answered in milliseconds.
    """
    if ABSTRACTS_RAW_PATH.exists():
        papers = load_abstracts(ABSTRACTS_RAW_PATH)
        source_label = "Local cache (data/raw/alzheimers_abstracts.json)"
    else:
        papers = fetch_abstract_papers()
        source_label = "Live Europe PMC API (resultType=core)"

    corpus = build_chunk_corpus(papers)
    assistant = BiomedicalRAGAssistant(corpus, confidence_threshold=CONFIDENCE_THRESHOLD)
    return assistant, len(papers), len(corpus), source_label


def render_rag_tab(
    assistant: BiomedicalRAGAssistant, top_k: int, threshold: float
) -> None:
    """Render Tab 1: Interactive Biomedical RAG Q&A with clickable PubMed citations."""
    st.subheader("Ask a Question About Alzheimer's Research")
    st.caption(
        "Answers are grounded strictly in retrieved Europe PMC abstracts. "
        "If no passage meets the relevance threshold, the assistant abstains instead of guessing."
    )

    if "selected_question" not in st.session_state:
        st.session_state["selected_question"] = EXAMPLE_QUESTIONS[0]

    # Quick example buttons so visitors can test grounded answers and the uncertainty guard.
    cols = st.columns(len(EXAMPLE_QUESTIONS))
    button_labels = [
        "Tau & Biomarkers",
        "Drug Repurposing / Trials",
        "Test Uncertainty Guard (Solar)",
    ]
    for col, label, example_q in zip(cols, button_labels, EXAMPLE_QUESTIONS):
        if col.button(label, width="stretch"):
            st.session_state["selected_question"] = example_q

    question = st.text_input(
        "Your biomedical question:",
        value=st.session_state["selected_question"],
        placeholder="e.g., What is the role of amyloid-beta plaques in cognitive decline?",
    )

    if not question.strip():
        st.info("Enter a question above or click one of the example buttons to start.")
        return

    # Apply the sidebar confidence threshold dynamically for this query.
    assistant.confidence_threshold = threshold
    response: dict[str, Any] = assistant.answer(question.strip(), top_k=top_k)

    if response["grounded"]:
        st.success(
            f"**GROUNDED** — Top cosine similarity: `{response['best_score']:.3f}` "
            f"(threshold: `{threshold:.2f}`)"
        )
        st.markdown("### Retrieved Evidence & Citations")
        for idx, hit in enumerate(response["hits"], start=1):
            pmid = hit.get("pmid")
            pubmed_url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None
            header = (
                f"**[{idx}] {hit['title']}**  \n"
                f"*{hit['journal_title']}* ({hit['pub_year']}) · "
                f"Relevance score: `{hit['score']:.3f}`"
            )
            with st.container(border=True):
                st.markdown(header)
                st.write(hit["text"])
                if pubmed_url:
                    st.markdown(f"[View on PubMed (PMID: {pmid})]({pubmed_url})")
                else:
                    st.caption("Preprint / Non-PubMed Europe PMC record (no PMID)")
    else:
        st.warning(
            f"**UNCERTAIN / ABSTAINED** — Top cosine similarity: `{response['best_score']:.3f}` "
            f"(below threshold `{threshold:.2f}`)"
        )
        st.write(response["answer"])


def render_dashboard_tab() -> None:
    """Render Tab 2: 10-Year Alzheimer's Publication Trends & ML Topic Clusters."""
    st.subheader("Alzheimer's Literature Trends & ML Insights (2016–2025)")
    st.caption(
        "Generated from Europe PMC metadata via our Pandas, SQLite, and scikit-learn pipeline."
    )

    charts = [
        (
            "10-Year Global Publication Growth (+158.7%)",
            FIGURES_DIR / "publications_by_year.png",
            "Global Europe PMC Alzheimer's publications grew from 11,474 in 2016 to 29,681 in 2025.",
        ),
        (
            "Top 10 Publishing Journals (2016–2025 Sample)",
            FIGURES_DIR / "top_journals.png",
            "Alzheimer's & Dementia leads publication volume in our 10-year stratified sample.",
        ),
        (
            "Unsupervised Research Themes (TF-IDF + K-Means)",
            FIGURES_DIR / "research_themes.png",
            "K-Means clustering surfaces distinct subtopics including tau pathology, biomarkers, mitochondrial therapeutics, and early detection.",
        ),
    ]

    for heading, chart_path, caption in charts:
        st.markdown(f"#### {heading}")
        if chart_path.exists():
            st.image(str(chart_path), caption=caption, width="stretch")
        else:
            st.info(f"Chart not found at `{chart_path}`. Run `python -m src.eda_papers` or `src.analyze_topics`.")


def main() -> None:
    """Configure page layout, sidebar controls, and the two main application tabs."""
    st.set_page_config(
        page_title="Biomedical Research Assistant",
        page_icon="🧬",
        layout="wide",
    )

    st.title("🧬 Biomedical Research Assistant — Alzheimer's Disease")
    st.write(
        "An end-to-end biomedical data & RAG portfolio app powered by the public "
        "[Europe PMC REST API](https://europepmc.org/RestfulWebService)."
    )

    with st.sidebar:
        st.header("Retrieval Controls")
        top_k = st.slider("Passages to retrieve (top_k)", min_value=1, max_value=5, value=DEFAULT_TOP_K)
        threshold = st.slider(
            "Uncertainty threshold (cosine similarity)",
            min_value=0.05,
            max_value=0.40,
            value=CONFIDENCE_THRESHOLD,
            step=0.01,
            help="If the best retrieved abstract scores below this value, the assistant abstains.",
        )

    try:
        assistant, num_papers, num_chunks, source_label = load_rag_engine()
    except requests.RequestException as exc:
        st.error(
            f"Could not load Alzheimer's abstracts from Europe PMC: {exc}. "
            "Please try again in a moment."
        )
        return

    with st.sidebar:
        st.divider()
        st.subheader("Indexed Knowledge Base")
        st.metric("Alzheimer's Abstracts", num_papers)
        st.metric("Overlapping Text Chunks", num_chunks)
        st.caption(f"Source: {source_label}")

    tab_rag, tab_dashboard = st.tabs(["🔎 Ask RAG Assistant", "📊 Literature & ML Dashboard"])
    with tab_rag:
        render_rag_tab(assistant, top_k=top_k, threshold=threshold)
    with tab_dashboard:
        render_dashboard_tab()


if __name__ == "__main__":
    main()
