# Third-party notices for the source candidate

The [MIT text](LICENSE) identifies the approved attribution for the project's own work. Upstream components retain their licenses. This source archive includes the two fonts below. Python wheels, npm dependencies, models and compiled application assets are installed or generated separately. The candidate is on hold pending review of the PDF stack and other release findings.

## Included files

| Asset | Source and terms | Complete notice |
| --- | --- | --- |
| Inter variable Latin | Inter Project Authors, Fontsource Variable Inter 5.3.2, SIL Open Font License 1.1 | [Inter license](frontend/public/assets/licenses/inter-LICENSE.txt) |
| JetBrains Mono variable Latin | JetBrains Mono Project Authors, Fontsource Variable JetBrains Mono 5.3.1, SIL Open Font License 1.1 | [JetBrains Mono license](frontend/public/assets/licenses/jetbrains-mono-LICENSE.txt) |

Keep these notices with the fonts. The Vite build copies both into the assets/licenses directory.

## Dependencies installed by the recipient

This is a review of the [Python requirements](backend/requirements.txt) and [npm lock](frontend/package-lock.json). Consult the notices supplied with each specific distribution. Review compiled and native dependencies again before distributing any wheels, binaries, generated JavaScript, container or bundled application.

- FastAPI, Pydantic, pydantic-settings, python-docx, MCP, argon2-cffi, jsonschema, pytest, pytest-cov, Ruff and pip report MIT terms. Uvicorn, HTTPX and lxml report BSD-3-Clause. OpenAI, ChromaDB, python-multipart and pip-audit report Apache-2.0. NumPy includes BSD, 0BSD, MIT, Zlib and CC0 components. orjson declares MPL-2.0 AND (Apache-2.0 OR MIT).
- The React packages, React Router, React Markdown, Recharts, Tailwind, rehype-highlight and remark-gfm report MIT. highlight.js uses BSD-3-Clause. lucide-react carries ISC attribution to Lucide Icons and Contributors. Retain the full upstream notices when distributing these assets. npm transitive entries also include MPL, Apache, BSD, BlueOak and CC0 terms.
- **PDF distribution hold.** PyMuPDF 2.2 provides the extraction implementation. Its installed metadata and [upstream terms](https://pymupdf.readthedocs.io/en/latest/about.html) describe AGPL or commercial licensing. The installed 2.2 pymupdf4llm and pymupdf_layout packages describe themselves as empty compatibility packages. Removing their requirement lines would leave the underlying implementation in place. No commercial license was acquired. Do not represent the combined application as cleared for MIT-only distribution.

The owner must resolve the PDF distribution terms before publication. No licensing conclusion follows solely from this inventory. See [Stage 7.1](docs/STAGE_7_1_RELEASE_CLEARANCE.md).
