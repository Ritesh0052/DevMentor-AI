# Third-party notices for the source candidate

Copyright (c) 2026 Ritesh Verma. See the [AGPL-3.0-only grant and preserved MIT rights](docs/LICENSING.md). Third-party code and assets retain their own terms. The repository includes the two fonts below. It does not include Python wheels, npm packages, compiled application bundles or model weights.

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
- PyMuPDF 2.2 and its MuPDF engine offer AGPL or commercial terms. The application follows the AGPL route. The two 2.2 compatibility packages are empty. Integrated layout models and native artifacts are distributed separately by upstream. See the [PDF scope and evidence](docs/LICENSING.md#pdf-scope).

For redistributed builds, retain applicable license and NOTICE files. Check MPL source obligations for orjson, certifi, tqdm and Lightning CSS, any secondary-license exclusions, native components and bundled icons. Package declarations do not replace an artifact review.
