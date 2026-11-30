#!/usr/bin/env python3
"""Count common AI-writing fingerprints in a text file.

Usage: python scan_fingerprints.py <file.txt|file.md> [--json]

The counts are prompts for a second look, not evidence of authorship.
"""
import json
import re
import sys

WORDS = [
    # verbs
    "delve", "delves", "delving", "underscore", "underscores", "underscoring",
    "leverage", "leverages", "leveraging", "harness", "harnessing", "foster",
    "fosters", "fostering", "navigate", "navigating", "illuminate",
    "illuminates", "showcase", "showcases", "showcasing", "facilitate",
    "facilitates", "facilitating", "bolster", "bolsters", "elevate",
    "elevates", "unlock", "unlocks", "embark", "embarks",
    # adjectives
    "pivotal", "crucial", "robust", "intricate", "multifaceted",
    "transformative", "comprehensive", "holistic", "dynamic", "profound",
    "meticulous", "meticulously", "seamless", "seamlessly", "nuanced",
    "paramount", "vital", "invaluable",
    # nouns
    "landscape", "realm", "tapestry", "paradigm", "paradigms", "interplay",
    "nuances", "testament", "synergy", "cornerstone",
    # promotional
    "revolutionary", "revolutionize", "revolutionise", "revolutionized",
    "revolutionised", "groundbreaking", "cutting-edge", "unprecedented",
    "game-changing", "state-of-the-art",
]

PHRASES = [
    r"in today'?s (rapidly )?(evolving|changing)",
    r"in recent years",
    r"it is (important|worth) (to note|noting)",
    r"underscores? the importance",
    r"(serves as )?a testament to",
    r"plays? an? (pivotal|crucial|key|vital|significant) role",
    r"a multifaceted approach",
    r"navigating the complexities",
    r"a deeper understanding of",
    r"in conclusion,? it is evident",
    r"not only\b.*?\bbut also",
    r"not merely\b",
    r"while [^.]{0,80} benefits,? (it|they) also (present|pose)",
    r"(further|more) research is needed",
    r"highlights? the need for further research",
    r"(studies|research|experts|researchers) (show|suggest|argue|indicate)s?\b",
    r"according to (studies|research|experts)",
]

LEFTOVERS = [
    r"\bcertainly!", r"\bhere(?: is|'s) (?:a|an|the|your)\b", r"i hope this helps",
    r"would you like me to", r"as requested", r"as an ai\b", r"knowledge cutoff",
    r"\[(?:insert|your )[^\]]*\]", r"\*\*", r"^#{1,6} ", r"^---$",
]

TRANSITIONS = ["moreover", "furthermore", "additionally", "notably",
               "consequently", "importantly", "overall", "ultimately",
               "in conclusion"]


def scan(text):
    low = text.lower()
    words = re.findall(r"[a-z][a-z'-]*", low)
    n_words = max(len(words), 1)
    vocab = {}
    for w in WORDS:
        c = len(re.findall(r"(?<![a-z-])" + re.escape(w) + r"(?![a-z-])", low))
        if c:
            vocab[w] = c
    phrases = {}
    for p in PHRASES:
        c = len(re.findall(p, low))
        if c:
            phrases[p] = c
    leftovers = {}
    for p in LEFTOVERS:
        c = len(re.findall(p, low, flags=re.M))
        if c:
            leftovers[p] = c
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    para_open = sum(1 for p in paragraphs
                    if any(p.lower().startswith(t) for t in TRANSITIONS))
    sent_open = sum(1 for s in sentences
                    if any(s.lower().startswith(t) for t in TRANSITIONS))
    em = text.count("—") + len(re.findall(r" – ", text))
    triplets = len(re.findall(r"\b\w+, \w+,? and \w+\b", low))
    trailing_ing = len(re.findall(
        r", (highlighting|underscoring|reflecting|emphasi[sz]ing|showcasing|"
        r"demonstrating|thereby \w+ing)\b", low))
    lens = [len(s.split()) for s in sentences]
    mean = sum(lens) / len(lens) if lens else 0
    sd = (sum((x - mean) ** 2 for x in lens) / len(lens)) ** 0.5 if lens else 0
    return {
        "words": n_words,
        "flagged_vocabulary": vocab,
        "flagged_vocabulary_total": sum(vocab.values()),
        "stock_phrases": phrases,
        "chatbot_or_markdown_leftovers": leftovers,
        "paragraph_opening_transitions": para_open,
        "sentence_opening_transitions": sent_open,
        "em_dashes": em,
        "em_dash_limit_for_length": max(1, n_words // 500),
        "possible_triplets": triplets,
        "trailing_ing_clauses": trailing_ing,
        "sentence_length_mean": round(mean, 1),
        "sentence_length_sd": round(sd, 1),
    }


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as f:
        r = scan(f.read())
    if "--json" in sys.argv:
        print(json.dumps(r, indent=2))
        return
    print(f"Words: {r['words']}")
    print(f"Flagged vocabulary ({r['flagged_vocabulary_total']}): "
          + (", ".join(f"{k}×{v}" for k, v in r["flagged_vocabulary"].items()) or "none"))
    print("Stock phrases: " + (", ".join(f"/{k}/×{v}" for k, v in r["stock_phrases"].items()) or "none"))
    print("Leftovers: " + (", ".join(f"/{k}/×{v}" for k, v in r["chatbot_or_markdown_leftovers"].items()) or "none"))
    print(f"Paragraph-opening transitions: {r['paragraph_opening_transitions']}"
          f"  (sentence-opening: {r['sentence_opening_transitions']})")
    print(f"Em dashes: {r['em_dashes']} (limit ~{r['em_dash_limit_for_length']})")
    print(f"Possible triplets: {r['possible_triplets']}")
    print(f"Trailing -ing clauses: {r['trailing_ing_clauses']}")
    print(f"Sentence length: mean {r['sentence_length_mean']}, sd {r['sentence_length_sd']}"
          "  (low sd = uniform rhythm)")
    print("\nThese counts are prompts for a second look, not evidence of authorship. "
          "Technical terms (e.g. 'robust standard errors') may be legitimate.")


if __name__ == "__main__":
    main()
