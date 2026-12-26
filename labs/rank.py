"""Compare pgvector recall with optional pairwise reranking."""
from argparse import ArgumentParser


def reorder(question, hits, scorer, keep):
    pairs = [(question, f"{title}\n{text}") for _, _, title, text, _ in hits]
    if not pairs:
        return []
    scores = scorer.predict(pairs)
    ranked = sorted(zip(scores, hits, strict=True), key=lambda pair: -float(pair[0]))
    return ranked[:keep]


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--recall", type=int, default=12)
    parser.add_argument("--keep", type=int, default=3)
    parser.add_argument("--model", default="BAAI/bge-reranker-base")
    args = parser.parse_args()
    if not 1 <= args.keep <= args.recall <= 100:
        parser.error("需要满足 1 <= keep <= recall <= 100")
    from storage import lookup
    from sentence_transformers import CrossEncoder

    candidates = lookup(args.question, args.recall)
    for src, i, title, _, score in candidates:
        print("召回", src, i, title, round(score, 4))
    model = CrossEncoder(args.model, max_length=512)
    for new_score, (src, i, title, _, _) in reorder(args.question, candidates, model, args.keep):
        print("重排", src, i, title, round(float(new_score), 4))
