# Known dependency advisories

Reviewed 22 December 2026. Both pinned releases are affected. All eight records list **no patched version**. Each classification is **demonstrably unreachable in the reviewed embedded paths**. This finding describes specific code paths and prerequisites. It cannot rule out other library internals or future changes.

| Advisory | Severity | Inclusive range | Prerequisite and reason the reviewed path excludes it |
| --- | --- | --- | --- |
| [CVE-2026-45829](https://github.com/advisories/GHSA-f4j7-r4q5-qw2c) | Critical | chromadb 1.0.0–1.5.9 | Unauthenticated server collection creation can load attacker-controlled model code. No server route exists and collection configuration is fixed. |
| [CVE-2026-45830](https://github.com/advisories/GHSA-2wm9-hf6c-p5cr) | High | chromadb 0.4.17–1.5.9 | An authenticated client can cross tenant boundaries. There is no tenant service. SQLite scopes documents to the owner before collection access. |
| [CVE-2026-45833](https://github.com/advisories/GHSA-36p7-vc44-83pf) | Critical | chromadb 0.4.17–1.5.9 | Server collection update permission can allow model code execution. No model configuration update is exposed. |
| [CVE-2026-45831](https://github.com/advisories/GHSA-xph7-9rjv-w5fr) | High | chromadb 0.5.0–1.5.9 | SimpleRBAC ignores resource scope. This provider is unused. |
| [CVE-2026-111182](https://github.com/advisories/GHSA-8w9h-qcf8-jg86) | High | orjson 2.0.10–3.13.0 | Decoder cache collisions can substitute object keys. Neither authentication nor external JSON handling selects this decoder. |
| [CVE-2026-111186](https://github.com/advisories/GHSA-gxwc-9pfr-x84p) | High | orjson 3.12.0–3.13.0 | Compact encoding of strings followed by numbers can corrupt memory. No affected serializer selected. |
| [CVE-2026-111189](https://github.com/advisories/GHSA-xx49-6mph-j9xm) | Moderate | orjson 3.5.0–3.13.0 | Decoding a released memoryview can read freed storage. No reviewed interface supplies such a view. |
| [CVE-2026-120506](https://github.com/advisories/GHSA-x24x-6cph-g679) | Critical | orjson 3.10.6–3.13.0 | Compact nested array closing can overflow the heap. No affected serializer selected. See earlier wheels below. |

CVE-2026-120506 also covers wheels for macOS and manylinux 3.8.4–3.8.9, musllinux 3.8.4–3.8.6 and Windows 3.8.4 and 3.8.6.

## Scope and controls

[Vector storage](../backend/rag.py) selects PersistentClient and RustBindingsAPI, uses fixed cosine configuration, disables collection embedding functions and supplies checked local vectors. Upload text and filenames enter documents and metadata. They cannot select a model repository. [SQLite](../backend/store.py) supplies owner-scoped manifests. Never expose Chroma HTTP endpoints or accept someone else's database.

Chroma requires orjson. Its Python HTTP clients and server use the package. Rust API configuration uses standard JSON. FastAPI's optional ORJSONResponse is unused. Reviewed provider, GitHub, MCP and application JSON paths do not select these conversion functions. [The embedded regression](../backend/tests/test_rag.py) rejects loads and dumps calls during synthetic upload, query and deletion. It also checks an attempted configuration override and cross-owner rejection. It does not exercise every transitive dependency or prove memory safety.

## Source-only exception

The owner conditionally accepts residual risk for distribution of these sources for trusted local use, pending final verification and publication approval. The exception rests on absent exploitation prerequisites, preserved tests and explicit operating limits. It does not clear the packages, change CI results or cover services, wheels, containers or compiled releases. Leave npm audit and pip-audit enabled and visible even when they fail.

Recheck both [ChromaDB](https://pypi.org/pypi/chromadb/1.5.9/json) and [orjson](https://pypi.org/pypi/orjson/3.13.0/json) before publication and on new alerts. Suspend the exception if a new path, server mode, serializer, dependency change or new evidence affects reachability. Review fixes promptly and verify persistence, ownership and indexing before adopting them. [Report issues privately](../SECURITY.md).
