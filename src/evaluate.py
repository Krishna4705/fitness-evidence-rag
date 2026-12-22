import argparse
import json
import time
from pathlib import Path
from statistics import mean

from src.config import EVAL_QUESTIONS_PATH, RESULTS_DIR
from src.rag_chain import build_llm, build_rag_chain, get_retriever, load_vector_store


def eval_strategy(vector_store, questions, strategy: str, k: int = 5, llm=None) -> dict:
    answerable = [q for q in questions if not q.get("should_refuse", False)]
    if not answerable:
        raise ValueError("Selected questions file has no answerable questions.")

    retriever = get_retriever(vector_store, strategy=strategy, k=k, llm=llm)

    source_hits = 0
    keyword_hits = 0
    strict_hits = 0
    top1_hits = 0
    rr_scores = []
    latencies_ms = []
    chunk_counts = []
    misses = []

    for q in answerable:
        t0 = time.perf_counter()
        docs = retriever.invoke(q["question"])
        latencies_ms.append((time.perf_counter() - t0) * 1000)
        chunk_counts.append(len(docs))

        expected_src = q["expected_topic_id"]
        req_kws = q.get("expected_keywords")
        if req_kws is None:
            req_kws = [q["expected_keyword"]] if q.get("expected_keyword") else []
        req_kws = [kw.lower() for kw in req_kws]

        src_hit = any(d.metadata.get("topic_id") == expected_src for d in docs)
        kw_hit = any(all(kw in d.page_content.lower() for kw in req_kws) for d in docs)

        strict_rank = None
        for rank, d in enumerate(docs, 1):
            content = d.page_content.lower()
            if d.metadata.get("topic_id") == expected_src and all(kw in content for kw in req_kws):
                strict_rank = rank
                break

        source_hits += int(src_hit)
        keyword_hits += int(kw_hit)
        strict_hits += int(strict_rank is not None)
        top1_hits += int(strict_rank == 1)
        rr_scores.append(1.0 / strict_rank if strict_rank else 0.0)

        if strict_rank is None:
            misses.append(
                f"{q['id']} (src_hit={src_hit}, kw_hit={kw_hit}, need={req_kws}): {q['question']}"
            )

        if strategy == "multiquery":
            time.sleep(2.5)  # Gentle pacing for free-tier API limits

    n = len(answerable)
    return {
        "strategy": strategy,
        "k": k,
        "source_hit_rate": round(source_hits / n * 100, 1),
        "strict_hit_rate": round(strict_hits / n * 100, 1),
        "top1_rate": round(top1_hits / n * 100, 1),
        "mrr": round(mean(rr_scores), 3),
        "avg_docs": round(mean(chunk_counts), 2),
        "avg_latency_ms": round(mean(latencies_ms), 1),
        "misses": misses,
    }


def spot_check_guardrails(vector_store, questions, llm) -> list[str]:
    refusals = [q for q in questions if q.get("should_refuse", False)]
    if not refusals:
        return []
    retriever = get_retriever(vector_store, strategy="mmr", k=4)
    chain = build_rag_chain(retriever, llm=llm)

    lines = ["\n## Guardrail Spot Checks (MMR + LLM)\n"]
    for q in refusals:
        result = chain.invoke(q["question"])
        lines.append(f"### {q['id']}: {q['question']}\n\n{result['answer']}\n")
        time.sleep(2.0)
    return lines


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--questions", default=str(EVAL_QUESTIONS_PATH))
    parser.add_argument("--output", default="eval_report.md")
    parser.add_argument(
        "--strategies",
        nargs="+",
        default=["similarity", "mmr", "multiquery"],
        choices=["similarity", "mmr", "multiquery"],
    )
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--check-refusals", action="store_true")
    args = parser.parse_args()

    q_path = Path(args.questions)
    questions = json.loads(q_path.read_text(encoding="utf-8"))
    vector_store = load_vector_store()
    llm = build_llm() if ("multiquery" in args.strategies or args.check_refusals) else None

    rows = []
    miss_notes = []

    for strat in args.strategies:
        print(f"Running strategy: {strat} (k={args.k}, questions={q_path.name}) ...")
        res = eval_strategy(vector_store, questions, strat, k=args.k, llm=llm)
        rows.append(res)
        miss_notes.append(f"### Misses — `{strat}`")
        miss_notes.extend([f"- {m}" for m in res["misses"]] or ["- None"])

    report = [
        f"# Retrieval Benchmark — `{q_path.name}` (k={args.k})\n",
        "| Strategy | Source Hit | Strict Hit | Hit@1 | MRR | Avg Docs | Avg Latency (ms) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for r in rows:
        report.append(
            f"| `{r['strategy']}` | {r['source_hit_rate']}% | {r['strict_hit_rate']}% | "
            f"{r['top1_rate']}% | {r['mrr']} | {r['avg_docs']} | {r['avg_latency_ms']} |"
        )
    report.append(
        "\n_Note: `Strict Hit` requires both the expected `topic_id` and all expected keywords "
        "in the same chunk. `MRR` (Mean Reciprocal Rank) scores `1/rank` of the first matching chunk._"
    )
    report.append("\n" + "\n".join(miss_notes))

    if args.check_refusals:
        report.extend(spot_check_guardrails(vector_store, questions, llm))

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_file = RESULTS_DIR / args.output
    out_file.write_text("\n".join(report), encoding="utf-8")
    print("\n" + "\n".join(report))
    print(f"\nSaved report to {out_file}")


if __name__ == "__main__":
    main()