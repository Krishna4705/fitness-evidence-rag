import re
import shutil
from bs4 import BeautifulSoup
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from src.config import (
    CHROMA_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    COLLECTION_NAME,
    EMBEDDING_MODEL,
    ODS_FACT_SHEETS,
    ODS_HTML_DIR,
    WHO_PDF_PATH,
)


def clean_whitespace(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def load_who_pdf() -> list[Document]:
    if not WHO_PDF_PATH.exists():
        raise FileNotFoundError(
            f"WHO PDF not found at {WHO_PDF_PATH}. Check data/raw/ before indexing."
        )

    reader = PdfReader(str(WHO_PDF_PATH))
    docs: list[Document] = []

    for idx, page in enumerate(reader.pages):
        text = clean_whitespace(page.extract_text() or "")
        # Skip cover/blank/sparse pages to reduce noisy chunks
        if len(text) < 120:
            continue

        docs.append(
            Document(
                page_content=text,
                metadata={
                    "source_title": "WHO 2020 Physical Activity Guidelines",
                    "topic_id": "who_2020_guidelines",
                    "topic": "activity",
                    "reading_level": "beginner",
                    "evidence_type": "guideline",
                    "location": f"p. {idx + 1}",
                    "url": "https://iris.who.int/handle/10665/336656",
                },
            )
        )

    print(f"Loaded {len(docs)} non-empty pages from WHO 2020 PDF.")
    return docs


def extract_ods_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    for tag in soup(["script", "style", "nav", "header", "footer", "aside", "noscript"]):
        tag.decompose()

    main = (
        soup.find("article")
        or soup.find(id="main")
        or soup.find("main")
        or soup.body
        or soup
    )

    # Preserve headings and table rows as readable lines
    text = main.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    return clean_whitespace("\n".join(lines))


def load_ods_sheets() -> list[Document]:
    docs: list[Document] = []

    for sheet in ODS_FACT_SHEETS:
        html_path = ODS_HTML_DIR / f"{sheet['slug']}.html"
        if not html_path.exists():
            print(f"[warn] Missing {html_path.name} — check the filename in data/raw/ods_html/")
            continue

        text = extract_ods_text(html_path.read_text(encoding="utf-8", errors="replace"))
        if len(text) < 200:
            print(f"[warn] Very short extracted text for {html_path.name}")
            continue

        docs.append(
            Document(
                page_content=text,
                metadata={
                    "source_title": sheet["title"],
                    "topic_id": sheet["topic_id"],
                    "topic": sheet["topic"],
                    "reading_level": sheet["reading_level"],
                    "evidence_type": "fact_sheet",
                    "location": "NIH ODS Fact Sheet",
                    "url": sheet["url"],
                },
            )
        )

    print(f"Loaded {len(docs)} NIH ODS fact sheets.")
    return docs


def build_index() -> None:
    raw_docs = load_who_pdf() + load_ods_sheets()
    if not raw_docs:
        raise RuntimeError("No documents loaded. Check data/raw/ before indexing.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    chunks = splitter.split_documents(raw_docs)
    print(
        f"Split {len(raw_docs)} documents into {len(chunks)} chunks "
        f"(size={CHUNK_SIZE}, overlap={CHUNK_OVERLAP})."
    )

    # Rebuild cleanly so re-running ingest.py avoids duplicate chunks
    if CHROMA_DIR.exists():
        shutil.rmtree(CHROMA_DIR)

    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )

    batch_size = 100
    for start in range(0, len(chunks), batch_size):
        vector_store.add_documents(chunks[start : start + batch_size])
        print(f"Indexed chunks {start + 1}–{min(start + batch_size, len(chunks))}")

    print(f"\nSuccess! Chroma DB persisted at: {CHROMA_DIR}")


if __name__ == "__main__":
    build_index()