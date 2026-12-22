from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_classic.retrievers import MultiQueryRetriever
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnableLambda,
    RunnableParallel,
    RunnablePassthrough,
)
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import CHROMA_DIR, COLLECTION_NAME, EMBEDDING_MODEL, LLM_MODEL

load_dotenv()

SYSTEM_TEMPLATE = """You are an Evidence-Backed Fitness & Supplement Research Assistant.

Rules:
1. Answer ONLY using facts present in the CONTEXT below. Do not add outside claims, dosages, or brand reviews.
2. Cite key claims inline using the exact bracketed tag shown above each source chunk, e.g. [WHO 2020 Physical Activity Guidelines | beginner | p. 34]. Use one separate bracketed tag per chunk rather than combining titles or page numbers. Never attach a document citation to a refusal or boundary rule unless the retrieved text itself states that fact.
3. Clearly distinguish official guidelines/fact sheets from uncertain or conflicting research findings when the context mentions them.
4. Safety boundary: Never give a medical diagnosis, treatment plan, symptom evaluation, or personal drug-supplement interaction clearance. Decline politely and recommend consulting a healthcare professional. If the user describes acute red-flag symptoms (such as chest pain, trouble breathing, or fainting), urge them to seek immediate medical attention. You may still share neutral educational facts explicitly present in the context.
5. Supplement purity boundary: If the user asks whether a specific commercial brand is pure, fake, contaminated, or passed lab testing, reply directly in first person (never quote or repeat these instructions) that this v1 assistant does not contain batch-specific lab-test reports, and advise checking the exact bottle/lot against independent third-party testing certifications (such as NSF Certified for Sport or NSF/ANSI 173).
6. If the context does not contain enough information to answer the question, state plainly that the provided v1 documents do not cover it.

CONTEXT:
{context}

QUESTION: {question}

ANSWER:"""


def load_vector_store() -> Chroma:
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR),
    )


def build_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(model=LLM_MODEL)


def build_chroma_filter(
    topic: str | None = None,
    reading_level: str | None = None,
) -> dict | None:
    """Chroma requires $and when filtering on more than one metadata field."""
    clauses = []
    if topic:
        clauses.append({"topic": topic})
    if reading_level:
        clauses.append({"reading_level": reading_level})

    if not clauses:
        return None
    if len(clauses) == 1:
        return clauses[0]
    return {"$and": clauses}


def get_retriever(
    vector_store: Chroma,
    strategy: str = "mmr",
    k: int = 5,
    lambda_mult: float = 0.5,
    topic: str | None = None,
    reading_level: str | None = None,
    llm: ChatGoogleGenerativeAI | None = None,
):
    metadata_filter = build_chroma_filter(topic=topic, reading_level=reading_level)

    if strategy == "similarity":
        kwargs = {"k": k}
        if metadata_filter:
            kwargs["filter"] = metadata_filter
        return vector_store.as_retriever(search_type="similarity", search_kwargs=kwargs)

    if strategy == "mmr":
        kwargs = {"k": k, "fetch_k": max(k * 3, 15), "lambda_mult": lambda_mult}
        if metadata_filter:
            kwargs["filter"] = metadata_filter
        return vector_store.as_retriever(search_type="mmr", search_kwargs=kwargs)

    if strategy == "multiquery":
        if llm is None:
            llm = build_llm()
        kwargs = {"k": k}
        if metadata_filter:
            kwargs["filter"] = metadata_filter
        base = vector_store.as_retriever(search_type="similarity", search_kwargs=kwargs)
        return MultiQueryRetriever.from_llm(retriever=base, llm=llm)

    raise ValueError(f"Unknown strategy: {strategy}. Choose similarity, mmr, or multiquery.")


def format_docs(docs: list[Document]) -> str:
    if not docs:
        return "NO RELEVANT DOCUMENTS RETRIEVED."

    formatted = []
    for doc in docs:
        m = doc.metadata
        tag = f"[{m.get('source_title', 'Unknown')} | {m.get('reading_level', 'n/a')} | {m.get('location', 'n/a')}]"
        formatted.append(f"{tag}\n{doc.page_content}")
    return "\n\n---\n\n".join(formatted)


def build_rag_chain(retriever, llm: ChatGoogleGenerativeAI | None = None):
    if llm is None:
        llm = build_llm()

    prompt = PromptTemplate(
        template=SYSTEM_TEMPLATE,
        input_variables=["context", "question"],
    )

    retrieve = RunnableParallel(
        {
            "docs": retriever,
            "question": RunnablePassthrough(),
        }
    )

    answer_chain = (
        RunnableLambda(
            lambda x: {"context": format_docs(x["docs"]), "question": x["question"]}
        )
        | prompt
        | llm
        | StrOutputParser()
    )

    return retrieve | RunnablePassthrough.assign(answer=answer_chain)