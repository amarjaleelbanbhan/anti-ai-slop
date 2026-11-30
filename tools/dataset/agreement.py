"""Inter-annotator agreement on nominal labels. Standard library only.

Implements percent agreement, Cohen's kappa (exactly two annotators, every item labelled by both), and
Krippendorff's alpha for nominal data (any number of annotators, missing labels allowed). Written here rather than
imported because the project's dataset tools are standard-library only; the formulas are short and are tested
against hand-computed cases in tests/test_annotation_workflow.py.
"""
from __future__ import annotations

from collections import Counter
from itertools import permutations


def percent_agreement(units: list[list[str]]) -> float | None:
    """Share of units with at least two labels where all labels are identical."""
    usable = [u for u in units if len(u) >= 2]
    if not usable:
        return None
    return sum(1 for u in usable if len(set(u)) == 1) / len(usable)


def cohen_kappa(a: list[str], b: list[str]) -> float | None:
    """Cohen's kappa for two annotators labelling the same items in the same order."""
    if len(a) != len(b) or not a:
        raise ValueError("cohen_kappa needs two equal-length, non-empty label lists")
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe == 1:
        return None  # undefined: both annotators used a single identical label throughout
    return (po - pe) / (1 - pe)


def krippendorff_alpha_nominal(units: list[list[str]]) -> float | None:
    """Krippendorff's alpha for nominal labels.

    `units` holds, for each item, the labels it received (annotators who skipped it are simply absent).
    Items with fewer than two labels are not pairable and are ignored. Returns None when undefined
    (fewer than two pairable values, or only one category used).
    """
    o: Counter[tuple[str, str]] = Counter()
    for labels in units:
        m = len(labels)
        if m < 2:
            continue
        for c, k in permutations(labels, 2):
            o[(c, k)] += 1 / (m - 1)
    n_c: Counter[str] = Counter()
    for (c, _k), v in o.items():
        n_c[c] += v
    n = sum(n_c.values())
    if n < 2 or len(n_c) < 2:
        return None
    observed = sum(v for (c, k), v in o.items() if c != k)
    expected = sum(n_c[c] * n_c[k] for c in n_c for k in n_c if c != k)
    return 1 - (n - 1) * observed / expected
