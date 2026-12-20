"""Check the order in which the posts introduce their terms.

    python scripts/term-graph.py

Each post has a dependency graph: a term lists what a reader has to have met
before the term can mean anything. The checker reports any term whose first
appearance comes in a sentence after the sentence that introduces what it
depends on. That is what makes a sentence like "the length moves between 8 and
32 tokens from one batch to the next" unreadable: length and batch have not been
introduced, and the reader has to hold an empty shell until they are.

Two exemptions, both deliberate. The opening hook may preview the point of the
post, and the alt text of a figure names the parts the figure itself labels.
Both are removed before the check, so what is measured is the body's order.

A term is matched in the exact form the graph lists, so a term that first
appears in the plural is written in the plural ("tokens", "blocks"). Tracking
both forms would match verbs: "answers" is not the noun "answer".
"""

import re
import sys
from pathlib import Path

POSTS = Path(__file__).resolve().parent.parent / "src" / "content" / "blog"

GRAPHS = {
    "induction-heads-the-jump-from-nothing-to-a-circuit.md": {
        "network": [],
        "string": [],
        "tokens": [],
        "weights": [],
        "position": ["tokens"],
        "copy": ["string"],
        "vector": ["tokens"],
        "table": ["vector"],
        "blocks": ["vector"],
        "attention": ["blocks"],
        "query": ["attention"],
        "softmax": ["attention"],
        "heads": ["blocks"],
        "readout": ["blocks"],
        "answer": ["tokens"],
        "loss": ["answer"],
        "price": ["loss"],
        "chance": ["loss"],
        "score": ["loss"],
        "accuracy": ["answer"],
        "training": ["network", "string"],
        "batch": ["training"],
        "length": ["string"],
        "seed": ["training"],
    },
    "grokking-from-memory-to-rule.md": {
        "network": [],
        "numbers": [],
        "token": ["numbers"],
        "vector": ["token"],
        "table": ["vector"],
        "block": ["vector"],
        "attention": ["block"],
        "query": ["attention"],
        "softmax": ["attention"],
        "MLP": ["block"],
        "readout": ["block"],
        "weights": ["network"],
        "answer": ["numbers"],
        "loss": ["answer"],
        "price": ["loss"],
        "accuracy": ["answer"],
        "training": ["network"],
        "batch": ["training"],
        "step": ["training"],
        "weight decay": ["weights", "training"],
    },
}


def first_index(text, term):
    match = re.search(r"(?<![\w-])" + re.escape(term) + r"(?![\w-])", text, re.I)
    return match.start() if match else None


def check(name, graph):
    text = (POSTS / name).read_text(encoding="utf-8")
    text = re.sub(r"^---.*?---", "", text, flags=re.S)      # frontmatter
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)       # alt text of figures
    text = re.sub(r"```.*?```", " ", text, flags=re.S)      # code blocks
    text = text.replace("_", " ").replace("*", " ")         # emphasis markers

    # The hook is three paragraphs and previews the point; the body is what has
    # to introduce the terms in order.
    paragraphs = [p for p in text.split("\n\n") if p.strip()]
    body = "\n\n".join(paragraphs[3:])

    # Terms are compared by sentence: one sentence may introduce two at once ("a
    # string of tokens"), but a term may not appear in a sentence before the one
    # that introduces what it depends on.
    sentences = [s for s in re.split(r"(?<=[.!?:])\s+|\n", body) if s.strip()]
    where = {}
    for term in graph:
        where[term] = next(
            (i for i, s in enumerate(sentences) if first_index(s, term) is not None), None
        )

    problems = 0
    for term, needs in graph.items():
        here = where[term]
        if here is None:
            print(f"  ! {term} never appears")
            continue
        for need in needs:
            there = where.get(need)
            if there is None or there > here:
                print(f"  ! {term} in sentence {here}, before {need} in sentence {there}")
                problems += 1

    print(f"{name}: {problems} problem(s)")
    return problems


if __name__ == "__main__":
    total = sum(check(name, graph) for name, graph in GRAPHS.items())
    sys.exit(1 if total else 0)
