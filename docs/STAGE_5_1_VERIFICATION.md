# Stage 5.1 verification

## Automated checks

380 backend tests passed with 91% coverage (93% for projects.py), including seven project tests. Ruff lint and formatting, pip check, both TypeScript checks and production build passed. Vitest passed 21 tests. Biome reported 39 warnings and 37 informational findings, no errors. Edge passed 12, skipped three opt-in Ollama tests. A selector timeout in the new test was fixed using the accessible combobox role. Focused and complete reruns passed. Project browser steps used mocked HTTP responses for import, answering and report reopening. Backend tests separately exercised persistence, isolation, filtering, path handling, alternatives, missing evidence and contradictory credit.

## Real public MCP samples

- pypa/sampleproject at 621e4974ca25ce531773def586ba3ed8e736b3fc. Instead of noxfile signatures, the focus was src/sample/simple.py lines 1–2 with add_one and its return expression. Also src/sample/__init__.py, README.md, pyproject.toml and tests/test_simple.py. The README identified the packaging tutorial.
- karpathy/micrograd at 7bc720e951fe422b8f8814aa5aa1b64121d26b4c. Instead of setup and installation text, micrograd/engine.py lines 54–70 showed backward traversal and micrograd/nn.py lines 13–28 showed neuron computation. README.md described autodiff. test/test_engine.py showed torch as a test import. Four files retained, one omitted.
- pallets/flask at 49943b5a94413a530761350f04e896f76e8d620e. The initial extraction mistook an example in documentation for implementation. A second read-only import after the tokenizer correction showed handler lookup in src/flask/sansio/app.py lines 869–892, src/flask/blueprints.py, README.md, pyproject.toml and tests/test_request.py. This displaced CLI and documentation configuration. Earlier samples were reused without another import.

## Groq Fast, openai/gpt-oss-20b

Isolated synthetic storage, one Adaptive Practice turn per case, real provider through the API. Four questions and four evaluations on first attempts, eight of twelve requests, no live retries. Exact-path fallback supplied the first and third question. All four reports persisted. A console encoding error after the third grade interrupted printing. The saved grade was inspected read-only and only the outstanding Flask answer was submitted afterward.

| Case | Question ms | Evaluation ms | AI estimate | Observation |
|---|---:|---:|---:|---|
| Sampleproject, trace add_one and qualify unknown callers | 1796 | 2219 | 100 | No unsupported gap. Reference only named a file. |
| Micrograd, explain postorder, shared inputs and a counterfactual | 2390 | 984 | 90 | No errors or missing points. Reference only named the file and symbol. |
| Micrograd, falsely claim zero seed, forward order and repeated visits | 859 | 1610 | 100 | Failed negative control. All three statements credited despite a contradictory reference. |
| Flask, explain lookup order and fallbacks | 985 | 3562 | 100 | Useful standalone explanation. |

After the first three grades, repository response ordering and comparison instructions changed, short labels were excluded and a narrow direct conflict check was added. Flask used these changes. Offline replay of the third answer with its all-credit result now raises contradictory_claim. A fixture also verifies that a supported correction is retained. No replacement live grade or successful live correction was established. The check covers explicit forward-order claims about a named reversed loop, not arbitrary false claims. No inference was repeated to improve scores.

The owner’s original questions were not replayed verbatim. The successful cases cannot establish general grading accuracy. Selection, filtering, source ranges for partial routines and model interpretations remain heuristic. No fresh advisory audit or credential rotation. ChromaDB and orjson findings and unconfirmed rotation remain release blockers. Keep access local.
