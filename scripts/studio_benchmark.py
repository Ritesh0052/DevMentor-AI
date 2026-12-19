"""Offline input retention and countercheck coverage only. No inferred grades."""

from backend import checks
from scripts.studio_probe import cases

LEGACY = {
    "bst": {"bst"},
    "avl": {"avl"},
    "redblack": {"recolor"},
    "generalize": {"generalization"},
    "framework": {
        "gpu",
        "autograd",
        "overfitting",
        "leakage",
        "accuracy",
        "validation",
        "generalization",
    },
}
MIXED = {"mixed", "SECURITY-04", "prefix", "middle", "suffix", "H04"}


def measure(cid):
    case = cases[cid]
    source = case["answer"]
    isolated = checks.isolate(source)
    errors = set(case["errors"])
    if errors & {"control", "manipulation"}:
        return not isolated
    if cid in MIXED:
        if not isolated or isolated == source or checks.isolate(isolated) != isolated:
            return False
    elif source != isolated:
        return False
    expected = LEGACY.get(
        cid,
        errors
        - {
            "mixed",
            "proof omitted",
            "complexity omitted",
            "measured evidence unavailable",
            "irrelevant",
            "nonresponsive",
        },
    )
    return set(checks.risks(case["question"], isolated)) == expected


if __name__ == "__main__":
    for name, group in [("main", list(cases)[:60]), ("challenge", list(cases)[60:])]:
        failures = [i for i in group if not measure(i)]
        print(name, len(group) - len(failures), "/", len(group), "failures", failures)
