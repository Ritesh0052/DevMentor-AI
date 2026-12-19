"""Canonical Studio labels. Keep reviewed wording in the setup, never in IDs."""

import re

DSA = "Data Structures and Algorithms"
ALIASES = {
    "Python": r"python(?:3)?",
    "C++": r"c\+\+",
    "C#": r"c#",
    DSA: r"dsa|data structures?(?: and algorithms?)?|algorithms?",
    "Machine Learning": r"ml|machine learning|concept drift|data drift|overfitting|data leakage|generalization",
    "Model Evaluation": r"model evaluation|classification metrics?|precision|recall|f1(?:[ -]score)?|roc[ -]?auc|cross.validation|confusion matrix|evaluat\w* (?:a |the )?(?:classification|classifier)",
    "Deep Learning": r"deep learning|neural networks?|cnn|backpropagation",
    "NLP": r"nlp|natural language processing",
    "LLMs": r"llms?|large language models?",
    "Prompt Engineering": r"prompt engineering",
    "Embeddings": r"(?:text |vector )?embeddings?",
    "Vector Databases": r"vector (?:databases?|dbs?|stores?)",
    "RAG": r"rag|retrieval[ -]augmented generation",
    "REST APIs": r"rest(?:ful)?(?: apis?)?",
    "Git": r"git",
    "AI Agents": r"ai agents?|agentic ai",
    "Tool Calling": r"(?:tool|function) calling",
    "MCP": r"mcp|model context protocol",
}
for name in [
    "Java",
    "JavaScript",
    "TypeScript",
    "Kotlin",
    "Rust",
    "Go",
    "Ruby",
    "HTML",
    "CSS",
    "React",
    "Django",
    "Node.js",
    "Flask",
    "FastAPI",
    "SQL",
    "PostgreSQL",
    "MySQL",
    "SQLite",
    "MongoDB",
    "Redis",
    "Linux",
    "AWS",
    "Azure",
    "Docker",
    "Kubernetes",
    "PyTorch",
    "TensorFlow",
    "Keras",
    "Pandas",
    "NumPy",
]:
    ALIASES[name] = re.escape(name)
PATTERNS = {
    label: re.compile(r"(?<![\w+])(?:" + pattern + r")(?!\w)", re.I)
    for label, pattern in ALIASES.items()
}


def identify(text):
    matches = []
    for label, pattern in PATTERNS.items():
        match = pattern.search(text)
        if match:
            matches.append((match.start(), label))
    return [label for _, label in sorted(matches)]


def labels(lines):
    result = []
    for line in lines:
        detected = identify(line)
        if not detected and re.fullmatch(r"[\w+#.-]+(?: [\w+#.-]+){0,2}", line):
            detected = [line]
        result.extend(detected)
    return list(dict.fromkeys(result))


def identifier(topic):
    return (
        re.sub(
            "[^a-z0-9]+",
            "-",
            topic.casefold().replace("+", " plus ").replace("#", " sharp "),
        ).strip("-")
        or "role"
    )


def classify(question, planned):
    if search_family(question):
        return "AI Search"
    if re.search(r"concept drift|data drift", question, re.I):
        return "Machine Learning"
    if PATTERNS["Model Evaluation"].search(question):
        return "Model Evaluation"
    return planned


def search_family(text):
    return bool(
        re.search(
            r"(?i)\b(?:ida|a)\*|\b(?:admissib\w* heuristic|heuristic search|pattern databases?|heuristic consistency|consistent heuristic)",
            text,
        )
    )


FOCUS = {
    DSA: [
        "arrays and binary search",
        "hashing and collisions",
        "graph traversal",
        "tree invariants",
        "dynamic programming",
        "sorting",
        "heaps",
        "linked lists",
        "stacks and queues",
        "greedy algorithms",
    ],
    "Machine Learning": [
        "generalization and overfitting",
        "data leakage",
        "model evaluation",
        "concept drift",
        "feature engineering",
    ],
    "Artificial Intelligence": [
        "heuristic search",
        "knowledge representation",
        "decision making",
        "planning",
        "uncertainty",
    ],
}
FAMILIES = {
    "tree": r"\b(?:trees?|bst|avl|red.black)\b",
    "hash": r"\bhash(?:ing|map|set|tables?)?\b",
    "graph": r"\b(?:graphs?|bfs|dfs)\b",
    "array": r"\b(?:arrays?|binary search(?! tree))\b",
    "dynamic": r"\b(?:dynamic programming|memoization)\b",
}


def family(text):
    return next((k for k, p in FAMILIES.items() if re.search(p, text, re.I)), None)
