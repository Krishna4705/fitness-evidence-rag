import argparse
from src.rag_chain import build_llm, build_rag_chain, get_retriever, load_vector_store


def main() -> None:
    parser = argparse.ArgumentParser(description="Fitness & Supplement Evidence RAG (v1)")
    parser.add_argument(
        "--strategy",
        default="mmr",
        choices=["similarity", "mmr", "multiquery"],
    )
    parser.add_argument("--topic", choices=["activity", "supplement"], default=None)
    parser.add_argument("--level", choices=["beginner", "clinical"], default=None)
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--show-sources", action="store_true")
    args = parser.parse_args()

    print("Loading vector store and models...")
    vector_store = load_vector_store()
    llm = build_llm()
    retriever = get_retriever(
        vector_store,
        strategy=args.strategy,
        k=args.k,
        topic=args.topic,
        reading_level=args.level,
        llm=llm,
    )
    chain = build_rag_chain(retriever, llm=llm)

    print(
        f"Ready! strategy={args.strategy} | topic={args.topic or 'all'} | "
        f"level={args.level or 'all'} (type 'exit' to quit)\n"
    )

    while True:
        query = input("Ask > ").strip()
        if query.lower() in {"exit", "quit", "q"}:
            break
        if not query:
            continue

        result = chain.invoke(query)

        if args.show_sources:
            print("\n--- Retrieved Chunks ---")
            for i, d in enumerate(result["docs"], 1):
                m = d.metadata
                print(
                    f"{i}. [{m['source_title']} | {m['reading_level']} | {m['location']}]"
                )

        print("\n--- Answer ---")
        print(result["answer"])
        print()


if __name__ == "__main__":
    main()