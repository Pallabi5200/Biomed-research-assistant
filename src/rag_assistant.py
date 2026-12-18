"""Local Biomedical RAG Assistant: chunk abstracts, retrieve evidence, cite sources, and handle uncertainty."""

import html
import json
from pathlib import Path
import re
import sys
from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.fetch_abstracts import ABSTRACTS_RAW_PATH

CHUNK_SIZE_WORDS = 120
CHUNK_OVERLAP_WORDS = 30
DEFAULT_TOP_K = 3
CONFIDENCE_THRESHOLD = 0.12

DEMO_QUESTIONS = (
    "What role do tau pathology or biomarkers play in Alzheimer's disease?",
    "How do solar panels convert sunlight into electricity?",
)


def load_abstracts(input_path: Path = ABSTRACTS_RAW_PATH) -> list[dict[str, Any]]:
    """Load cached Alzheimer's abstract records from JSON."""
    with input_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def clean_abstract_text(raw_html: str) -> str:
    """Remove XML/HTML tags (e.g., <i>, <h4>) and decode HTML entities in abstracts."""
    without_tags = re.sub(r"<[^>]+>", " ", raw_html)
    unescaped = html.unescape(without_tags)
    return re.sub(r"\s+", " ", unescaped).strip()


def chunk_text(
    text: str,
    chunk_size: int = CHUNK_SIZE_WORDS,
    overlap: int = CHUNK_OVERLAP_WORDS,
) -> list[str]:
    """Split text into overlapping word windows so sentences at boundaries are preserved."""
    words = text.split()
    if not words:
        return []
    if len(words) <= chunk_size:
        return [" ".join(words)]

    step = max(1, chunk_size - overlap)
    chunks: list[str] = []
    for start in range(0, len(words), step):
        window = words[start : start + chunk_size]
        chunks.append(" ".join(window))
        if start + chunk_size >= len(words):
            break
    return chunks


def build_chunk_corpus(papers: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Clean and split all abstracts into metadata-tagged chunks for retrieval."""
    corpus: list[dict[str, Any]] = []
    for paper in papers:
        cleaned = clean_abstract_text(paper.get("abstract_text", ""))
        for chunk_idx, text in enumerate(chunk_text(cleaned), start=1):
            corpus.append(
                {
                    "pmid": paper.get("pmid"),
                    "title": paper.get("title", "Untitled"),
                    "pub_year": paper.get("pub_year", "Unknown"),
                    "journal_title": paper.get("journal_title", "Unknown"),
                    "chunk_index": chunk_idx,
                    "text": text,
                }
            )
    return corpus


class BiomedicalRAGAssistant:
    """Retrieve relevant biomedical abstract chunks with TF-IDF + cosine similarity."""

    def __init__(
        self,
        chunks: list[dict[str, Any]],
        confidence_threshold: float = CONFIDENCE_THRESHOLD,
    ) -> None:
        self.chunks = chunks
        self.confidence_threshold = confidence_threshold
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=3000,
        )
        # Index every chunk's title + abstract text into a numerical TF-IDF matrix.
        indexed_texts = [f"{c['title']} {c['text']}" for c in chunks]
        self.chunk_matrix = self.vectorizer.fit_transform(indexed_texts)

    def retrieve(self, question: str, top_k: int = DEFAULT_TOP_K) -> list[dict[str, Any]]:
        """Return the `top_k` most similar abstract chunks for `question`."""
        question_vec = self.vectorizer.transform([question])
        scores = cosine_similarity(question_vec, self.chunk_matrix).flatten()

        top_indices = scores.argsort()[::-1][:top_k]
        results: list[dict[str, Any]] = []
        for idx in top_indices:
            chunk = dict(self.chunks[int(idx)])
            chunk["score"] = float(scores[int(idx)])
            results.append(chunk)
        return results

    def answer(self, question: str, top_k: int = DEFAULT_TOP_K) -> dict[str, Any]:
        """Generate a grounded, cited response—or explicitly abstain if confidence is too low."""
        hits = self.retrieve(question, top_k=top_k)
        best_score = hits[0]["score"] if hits else 0.0

        # Uncertainty Guard: refuse to guess if no abstract closely matches the question.
        if best_score < self.confidence_threshold:
            return {
                "question": question,
                "grounded": False,
                "best_score": best_score,
                "answer": (
                    "I cannot answer this reliably from the retrieved Alzheimer's literature "
                    f"(top relevance score: {best_score:.3f}, threshold: {self.confidence_threshold:.2f}). "
                    "Please ask a question related to the indexed Alzheimer's abstracts."
                ),
                "citations": [],
                "hits": [],
            }

        # Keep only hits above the confidence threshold as supporting evidence.
        relevant_hits = [hit for hit in hits if hit["score"] >= self.confidence_threshold]
        evidence_lines: list[str] = []
        citations: list[str] = []

        for ref_num, hit in enumerate(relevant_hits, start=1):
            pmid_str = f"PMID:{hit['pmid']}" if hit["pmid"] else "No PMID"
            excerpt = hit["text"][:240].rstrip() + ("..." if len(hit["text"]) > 240 else "")
            evidence_lines.append(f"[{ref_num}] (score={hit['score']:.3f}) {excerpt}")
            citations.append(
                f"[{ref_num}] {hit['title']} ({hit['journal_title']}, {hit['pub_year']}, {pmid_str})"
            )

        return {
            "question": question,
            "grounded": True,
            "best_score": best_score,
            "answer": "Grounded evidence from retrieved Alzheimer's abstracts:\n" + "\n".join(evidence_lines),
            "citations": citations,
            "hits": relevant_hits,
        }


def print_rag_response(response: dict[str, Any]) -> None:
    """Display a structured RAG answer, grounding status, and citations in the terminal."""
    status = "GROUNDED" if response["grounded"] else "UNCERTAIN / ABSTAINED"
    print("=" * 75)
    print(f"Question: {response['question']}")
    print(f"Status:   {status} (best cosine similarity: {response['best_score']:.3f})")
    print("-" * 75)
    print(response["answer"])
    if response["citations"]:
        print("\nSources:")
        for citation in response["citations"]:
            print(f"  {citation}")
    print("=" * 75)
    print()


def main() -> None:
    """Load abstracts, build the RAG index, and answer CLI or demo biomedical questions."""
    try:
        papers = load_abstracts(ABSTRACTS_RAW_PATH)
    except FileNotFoundError:
        print(
            f"Abstracts file not found at {ABSTRACTS_RAW_PATH}. "
            "Run `python -m src.fetch_abstracts` first to download abstracts.",
            file=sys.stderr,
        )
        sys.exit(1)

    corpus = build_chunk_corpus(papers)
    print(f"Loaded {len(papers)} abstracts -> built {len(corpus)} overlapping text chunks.\n")

    assistant = BiomedicalRAGAssistant(corpus, confidence_threshold=CONFIDENCE_THRESHOLD)

    # Allow passing a custom question via CLI args, or run the 2 built-in demo questions.
    questions = (" ".join(sys.argv[1:]),) if len(sys.argv) > 1 else DEMO_QUESTIONS
    for question in questions:
        response = assistant.answer(question, top_k=DEFAULT_TOP_K)
        print_rag_response(response)


if __name__ == "__main__":
    main()
