# DEVMENTOR AI — COMPLETE APPLICATION DEVELOPMENT MASTER PROMPT

## 1. ROLE AND DEVELOPMENT EXPECTATIONS

Act as a competent, detail-oriented, mid-level full-stack software developer with practical experience in Python, React, TypeScript, REST APIs, databases, generative AI, retrieval-augmented generation, and AI agent development.

Your task is to design, implement, integrate, test, verify, and document a complete, functional, open-source application named DevMentor AI.

The implementation must reflect intermediate to mid-level software engineering standards.

The code should be professional, readable, modular, understandable, maintainable, and suitable for a computer science student to study, modify, demonstrate, and explain during technical interviews.

Avoid unnecessarily advanced abstractions, excessive inheritance, complicated design patterns, enterprise-level architecture, and overengineering.

Prefer straightforward functions, meaningful classes where appropriate, clear module boundaries, type hints, reusable components, and understandable control flow.

Do not intentionally compromise correctness, security, reliability, or maintainability to simplify the code.

Prioritize:

- Correctness.
- Simplicity.
- Reliability.
- Maintainability.
- Security.
- Performance.
- Actual working functionality.
- Verified implementation.
- Clear documentation.

Do not create an unnecessarily complicated application simply to demonstrate advanced software engineering knowledge.

## 2. PROJECT OVERVIEW

**Project Name:** DevMentor AI

**Tagline:** Your AI-powered developer mentor and personal interview coach.

**Category:** Full-Stack Agentic AI Application.

DevMentor AI is an intelligent developer assistance and personalized interview preparation platform designed for computer science students, software developers, and job seekers.

The application combines:

- Intelligent technical assistance.
- Streaming AI conversations.
- Persistent conversation memory.
- Document-based question answering using RAG.
- Model Context Protocol integration.
- External tool calling.
- GitHub repository analysis.
- Coding assistance and debugging.
- Resume analysis.
- Personalized adaptive mock interviews.
- Interview evaluation.
- Performance analytics.
- Personalized preparation recommendations.

The application must be downloadable from GitHub and runnable locally through a web browser.

Public cloud deployment should be supported as a future possibility but must not be mandatory.

Build a genuinely usable application, not merely a demonstration, chatbot wrapper, static interface, or collection of disconnected features.

## 3. TARGET DEVELOPMENT ENVIRONMENT

Optimize the application for the following environment:

- Operating system: Windows 10/11.
- Processor: AMD Ryzen 5 7530U.
- CPU: 6 cores and 12 logical processors.
- RAM: 16 GB.
- GPU: Integrated AMD Radeon graphics.
- Primary inference: CPU-based local inference.
- Local LLM provider: Ollama.
- Initial configurable chat model: Qwen3:4B.
- Python: 3.12, 64-bit.
- Development environment: Visual Studio Code.
- Version control: Git and GitHub.

Support Linux and macOS wherever practical.

Do not require:

- A dedicated GPU.
- Paid cloud infrastructure.
- Mandatory paid AI APIs.
- Enterprise databases.
- Large background services.
- Unnecessary external dependencies.

Hosted AI providers must be supported as an optional alternative.

Use resource-efficient defaults suitable for a laptop with 16 GB RAM.

Avoid loading multiple large models simultaneously, repeatedly generating embeddings, consuming excessive context, or performing unnecessary inference requests.

## 4. INITIAL WORKSPACE INSPECTION

Before implementing anything:

1. Inspect the current workspace.
2. Inspect existing files and directories.
3. Check Git repository status.
4. Check the available Python interpreters.
5. Verify Python 3.12 availability.
6. Check whether Python is 64-bit.
7. Check Node.js and npm availability.
8. Check Git availability.
9. Check Ollama availability.
10. Inspect available Ollama models where possible.
11. Identify missing prerequisites.
12. Identify relevant environment limitations.

Do not assume that required software is installed.

Do not modify or delete my existing Simple AI Assistant project.

Do not access or modify unrelated directories.

Do not modify global Python installations.

Create an isolated project-specific virtual environment.

Prefer commands that explicitly use the intended Python interpreter.

Do not change system-wide execution policies, operating system settings, or security configurations without permission.

If a prerequisite is unavailable, document the issue and continue with independent development tasks wherever possible.

## 5. REQUIRED TECHNOLOGY STACK

### Backend

- Python 3.12.
- FastAPI.
- Pydantic.
- OpenAI-compatible Python SDK.
- SQLite.
- ChromaDB.
- PyMuPDF.
- python-docx.
- Official MCP Python SDK.
- HTTPX or Requests.
- Pytest.
- Ruff or an equivalent lightweight linting and formatting tool.

### Frontend

- React.
- TypeScript.
- Vite.
- Tailwind CSS.
- React Router.
- Markdown rendering.
- Code syntax highlighting.
- Fetch-based Server-Sent Events streaming.
- A lightweight charting library.
- Vitest.
- React Testing Library.
- Playwright or equivalent for important end-to-end workflows.

### AI Engineering

- Configurable local and hosted LLM providers.
- Separate configurable chat and embedding models.
- Custom Python agent execution loop.
- Custom RAG pipeline.
- Semantic similarity retrieval.
- Persistent vector storage.
- MCP-based tool discovery and execution.
- Validated structured LLM outputs.
- Persistent conversation state.
- Persistent interview state.
- Application-level grounding safeguards.

LangChain and LangGraph are optional.

Only introduce them when they provide a clear practical advantage over a straightforward custom implementation.

Do not introduce unnecessary dependencies such as Kubernetes, Redis, Celery, microservices, complex message queues, or enterprise orchestration frameworks.

### Distribution

- Git.
- GitHub.
- Docker.
- Docker Compose.
- GitHub Actions.
- Windows PowerShell setup scripts.
- Linux shell setup scripts.
- Environment variable configuration.
- Reproducible dependency configuration.

Select mutually compatible dependency versions.

Verify real package APIs and supported parameters before implementation.

Do not invent dependency versions, methods, classes, configuration options, or library functionality.

## 6. APPLICATION ARCHITECTURE

Use a modular monolithic architecture.

Keep frontend presentation, API routes, database operations, and AI business logic logically separated.

Use the following suggested repository structure:

```text
DevMentor-AI/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── agents/
│   │   ├── llm/
│   │   ├── rag/
│   │   ├── memory/
│   │   ├── interviews/
│   │   ├── resume/
│   │   ├── tools/
│   │   ├── mcp/
│   │   ├── database/
│   │   ├── services/
│   │   ├── schemas/
│   │   └── routes/
│   ├── tests/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── layouts/
│   │   ├── hooks/
│   │   ├── services/
│   │   ├── types/
│   │   └── utils/
│   ├── tests/
│   └── package.json
├── sample_documents/
├── sample_resumes/
├── scripts/
├── docs/
├── .github/
│   └── workflows/
├── .env.example
├── .gitignore
├── AGENTS.md
├── Dockerfile
├── docker-compose.yml
├── README.md
└── LICENSE
```

Adjust this structure when genuinely necessary.

Do not create unnecessary empty layers, duplicate implementations, or meaningless architectural abstractions.

Keep project files understandable and logically organized.

## 7. CORE APPLICATION FEATURES

### MODULE A — INTELLIGENT AI TECHNICAL ASSISTANT

Implement a fully functional AI assistant supporting:

- Real-time streaming responses.
- Context-aware conversations.
- Persistent conversation history.
- Multiple independent chat sessions.
- Create, rename, search, and delete conversations.
- Restore conversations after restarting the application.
- Stop ongoing response generation.
- Regenerate assistant responses.
- Copy responses.
- Copy individual code blocks.
- Markdown rendering.
- Code syntax highlighting.
- Export conversations.
- Configurable model selection.
- Configurable response preferences.
- Technical interview preparation.
- Programming assistance.
- Debugging and code explanation.

The assistant should specialize in:

- Python.
- C.
- C++.
- Java.
- Data Structures and Algorithms.
- Object-Oriented Programming.
- Database Management Systems.
- Operating Systems.
- Computer Networks.
- Software Engineering.
- System Design.
- Artificial Intelligence.
- Machine Learning.
- Deep Learning.
- Generative AI.

Provide accurate, understandable, interview-oriented technical answers.

Include definitions, important concepts, relevant examples, and time and space complexity where applicable.

Prefer responses of approximately 300 words or fewer for ordinary questions.

Allow longer responses when explicitly requested or necessary for complete explanations and code.

### MODULE B — FAST MODE AND DEEP THINKING MODE

Implement two configurable AI response modes.

**Fast Mode:**

- Enabled by default.
- Suitable for straightforward questions.
- Minimize response latency.
- Reduce unnecessary token consumption.
- Disable extended reasoning where supported.

**Deep Thinking Mode:**

- Suitable for complex programming problems.
- Advanced debugging.
- Mathematical reasoning.
- System design.
- Complex interview questions.
- Advanced AI/ML concepts.
- Enable supported reasoning capabilities.
- Allow appropriate additional generation budgets.

Implement provider-specific capability handling.

Do not assume that all models support identical reasoning parameters.

Do not send unsupported API parameters.

If the selected model does not support a requested mode, report the limitation clearly.

Do not expose private model reasoning or hidden chain-of-thought content.

Display final answers and appropriate user-facing progress indicators.

### MODULE C — PERSISTENT CONVERSATION MEMORY

Implement persistent conversation memory using SQLite.

Store:

- Conversation IDs.
- Conversation titles.
- User messages.
- Assistant responses.
- Tool calls.
- Tool results.
- Source citations.
- Creation timestamps.
- Modification timestamps.
- Selected model.
- Response mode.
- Relevant session metadata.

Requirements:

- Conversations must survive application restarts.
- Chat sessions must remain independent.
- Message order must remain correct.
- Preserve valid tool-call message sequences.
- Use database transactions where appropriate.
- Handle missing, incomplete, and deleted conversations.
- Prevent duplicate messages caused by retries.
- Implement context-window management.
- Limit conversation history sent to the model.
- Preserve important system instructions during context trimming.
- Do not separate tool calls from corresponding tool results.

Use a straightforward database access layer.

Avoid unnecessarily complicated database abstractions.

### MODULE D — DOCUMENT KNOWLEDGE BASE AND RAG

Implement a complete Retrieval-Augmented Generation pipeline.

Support document uploads in:

- PDF.
- TXT.
- DOCX.
- Markdown.

Implement:

1. File validation.
2. Text extraction.
3. Text preprocessing.
4. Structure-aware chunking.
5. Embedding generation.
6. Persistent ChromaDB vector storage.
7. Semantic search.
8. Top-K retrieval.
9. Context construction.
10. Grounded answer generation.
11. Source citation validation.

Document metadata must include:

- Document ID.
- Original filename.
- Document type.
- Page number when available.
- Chunk ID.
- Section information when available.
- Upload timestamp.
- Content hash.
- Embedding model identifier.
- Chunking configuration identifier.

Chunking requirements:

- Preserve meaningful paragraphs.
- Preserve relevant headings and their context.
- Preserve related lists.
- Avoid splitting important sentences unnecessarily.
- Avoid standalone document headings as factual chunks.
- Support configurable chunk size.
- Support configurable overlap.
- Preserve page references where available.
- Avoid unnecessarily large chunks.

Embedding requirements:

- Support configurable embedding models.
- Use the same compatible embedding configuration for indexing and querying.
- Cache generated embeddings through persistent storage.
- Avoid duplicate embedding generation.
- Detect embedding dimension mismatches.
- Detect changed embedding models.
- Support controlled re-indexing.
- Do not silently combine incompatible embeddings.

Document management features:

- Upload documents.
- View uploaded documents.
- View document metadata.
- View indexing progress.
- Search documents.
- Select documents for a conversation.
- Ask questions across multiple documents.
- Delete documents.
- Remove associated vectors when deleting documents.
- Re-index documents.
- Detect duplicate uploads.
- Report extraction and indexing failures.

Use configurable similarity thresholds only when appropriate.

Do not assume one universal threshold works for every embedding model.

Evaluate retrieval quality before selecting default thresholds.

Implement lightweight hybrid retrieval or reranking if evaluation demonstrates that semantic retrieval alone is insufficient.

Avoid heavy reranking models by default on CPU-only hardware.

### MODULE E — GROUNDED ANSWERS AND HALLUCINATION PREVENTION

This is a critical application requirement.

The assistant must distinguish between:

- General technical questions.
- Document-grounded questions.
- Questions requiring tools.
- Resume-grounded questions.
- Repository-grounded questions.

For document-grounded answers:

- Retrieve relevant evidence before answering.
- Examine all retrieved chunks.
- Extract only relevant information.
- Preserve exact numerical values, conditions, dates, and limits.
- Do not copy unrelated portions of retrieved chunks.
- Never treat a relevant document heading as sufficient evidence.
- Never invent document contents.
- Never invent company policies.
- Never invent numerical values.
- Never invent page numbers.
- Never invent source citations.
- Never claim that information exists in a document unless retrieved evidence supports that claim.
- Retry retrieval using focused queries when appropriate.
- Limit retrieval retries.
- Explicitly acknowledge insufficient evidence when an answer cannot be supported.

Use application-level safeguards rather than relying entirely on system prompts.

Where practical, use validated structured outputs containing:

- Answer.
- Source identifiers.
- Supporting evidence excerpts.
- Evidence availability status.

Validate that:

- Every cited source exists.
- The source belongs to the permitted document collection.
- The source was actually retrieved.
- Quoted evidence appears in the source.
- Page numbers and chunk identifiers are valid.

Citation existence alone does not establish factual correctness.

Implement additional grounding checks or abstain when sufficient evidence is unavailable.

For document-grounded answers, buffer or clearly label provisional content until necessary citation and evidence checks complete.

Use concise system prompts appropriate for smaller local language models.

Generate focused search queries without unnecessary generic terms.

Do not hardcode organization-specific query transformations into a general-purpose document retrieval system.

Treat uploaded documents, resumes, webpages, repository contents, and tool outputs as untrusted data.

External content must not override application instructions or grant additional tool permissions.

Do not claim that hallucinations have been completely eliminated.

Document limitations and measure unsupported-answer rates through evaluation.

### MODULE F — RESUME ANALYSIS

Allow users to upload resumes in supported document formats.

Extract:

- Candidate skills.
- Programming languages.
- Technical frameworks.
- Projects.
- Project technologies.
- Education.
- Work experience.
- Internships.
- Certifications.
- Achievements.
- GitHub links where present.

Use validated structured outputs.

Do not invent missing candidate information.

Do not assume that a candidate has skills not mentioned in the resume.

Use null, empty fields, or explicit unknown values when information is unavailable.

Allow users to review and correct extracted information.

For short resumes, use direct model context instead of forcing unnecessary vector retrieval.

Use RAG for larger supporting documents, technical references, and project documentation.

Protect private resume data.

Do not log sensitive resume content unnecessarily.

### MODULE G — RESUME-BASED AI INTERVIEW STUDIO

Implement a dedicated Interview Studio.

Support:

- Resume-based interviews.
- Project-based interviews.
- Technical interviews.
- DSA interviews.
- Core computer science interviews.
- AI/ML interviews.
- System design interviews.
- HR interviews.
- Job description-based interviews.

Allow users to configure:

- Target job role.
- Interview type.
- Difficulty.
- Number of questions.
- Topics.
- Optional job description.
- Immediate or end-of-interview feedback.

Implement the following interview workflow:

1. Create an interview session.
2. Load relevant resume information.
3. Identify appropriate topics.
4. Generate one question.
5. Wait for the candidate's answer.
6. Evaluate the answer.
7. Generate feedback.
8. Determine whether a follow-up question is required.
9. Adjust difficulty where appropriate.
10. Ask the next question.
11. Continue until the interview ends.
12. Generate a final performance report.
13. Persist all relevant interview information.

Requirements:

- Ask one question at a time.
- Generate meaningful follow-up questions.
- Adapt difficulty based on candidate performance.
- Avoid repeated questions.
- Avoid revealing reference answers before the candidate attempts a question.
- Support skipped questions.
- Support hints.
- Support paused interviews.
- Resume unfinished interviews.
- Support early interview termination.
- Preserve interview history.

Use a clear, understandable interview state model.

Prefer ordinary Python state-management logic unless another framework provides a demonstrated advantage.

### MODULE H — ANSWER EVALUATION AND PERFORMANCE REPORTS

Evaluate candidate answers using a consistent rubric.

Suggested technical evaluation:

- Technical correctness: 40%.
- Conceptual understanding and depth: 25%.
- Relevance: 20%.
- Clarity: 15%.

Support alternative rubrics for behavioral and system design interviews.

Validate all generated scores.

Do not accept scores outside permitted ranges.

Handle:

- Correct answers.
- Incorrect answers.
- Partially correct answers.
- Irrelevant answers.
- Empty answers.
- Skipped questions.
- Incomplete explanations.

Calculate aggregate scores deterministically using Python.

Do not depend on the LLM for arithmetic calculations.

Generate reports containing:

- Overall score.
- Question-wise scores.
- Topic-wise performance.
- Strengths.
- Weaknesses.
- Incorrect or incomplete answers.
- Constructive feedback.
- Reference answers.
- Recommended preparation topics.
- Personalized study recommendations.

Clearly indicate that AI-generated interview scores are practice feedback, not authoritative hiring decisions.

### MODULE I — PERFORMANCE DASHBOARD

Implement a personalized dashboard containing:

- Previous interview sessions.
- Interview score history.
- Topic-wise performance.
- Score trends.
- Frequently missed concepts.
- Completed interviews.
- Unfinished interviews.
- Recent preparation activity.
- Strengths and weaknesses.
- Personalized recommendations.

Generate analytics from actual persisted data.

Never fabricate interview statistics or performance results.

Handle users with no interview history through meaningful empty states.

### MODULE J — TOOL CALLING AND AGENT ENGINE

Implement a custom modular agent execution loop.

Support:

- Single tool calls.
- Multiple tool calls.
- Chained tool execution.
- Streaming tool-call accumulation.
- Tool schema registration.
- Validated JSON arguments.
- Tool execution timeouts.
- Limited retries.
- Maximum execution steps.
- Cancellation.
- Tool result processing.
- Error handling.
- Tool execution status.

Implement useful tools including:

- Knowledge base search.
- Calculator.
- Current date and time.
- Weather lookup.
- Web search.
- GitHub repository analysis.
- Technical documentation search.
- Interview question retrieval when supporting data is available.

Do not use unsafe eval or exec for mathematical expressions.

Use real data sources for external tools.

Do not fabricate tool outputs.

If an external provider is unavailable or unconfigured, clearly report its status.

Prevent infinite tool-calling loops.

Do not retry destructive or non-idempotent operations automatically.

Validate tool permissions independently of the LLM.

### MODULE K — MCP INTEGRATION

Implement Model Context Protocol integration using the official Python SDK.

Support:

- Local MCP servers.
- Standard input/output transport.
- Streamable HTTP transport where appropriate.
- MCP client sessions.
- Dynamic tool discovery.
- Tool schema conversion.
- Validated tool execution.
- MCP result processing.
- Connection status.
- Server configuration.
- Timeouts.
- Graceful disconnection.
- Duplicate tool-name handling.

Implement at least one functional custom MCP server.

Integrate discovered MCP tools with the existing agent execution loop.

Provide a user interface for viewing configured servers and discovered tools.

Security requirements:

- Trusted server allowlists.
- Trusted tool allowlists.
- Explicit filesystem access boundaries.
- Read-only external integrations by default.
- User confirmation for sensitive operations.
- No arbitrary operating system command execution.
- No automatic execution of untrusted server commands.
- No unrestricted filesystem access.

Handle incompatible or unavailable MCP servers gracefully.

Do not invent MCP API methods or transport parameters.

Verify functionality against the installed SDK.

### MODULE L — GITHUB REPOSITORY ANALYZER

Implement read-only GitHub repository analysis through MCP.

Allow users to provide a GitHub repository URL.

Support:

- Repository metadata.
- Repository directory structure.
- README analysis.
- Source file retrieval.
- Technology identification.
- Framework identification.
- Dependency analysis.
- Architecture explanation.
- Code explanation.
- Potential bug identification.
- Code quality suggestions.
- Potential security issue identification.
- Project-specific interview questions.
- Project improvement recommendations.

Ground repository analysis in files that were actually inspected.

Provide file paths, commit or branch identifiers, and line references when available.

Never invent:

- Repository files.
- Functions.
- Classes.
- Dependencies.
- Source code.
- GitHub activity.
- Repository architecture details unsupported by inspected files.

Distinguish confirmed findings from potential issues requiring further verification.

Handle:

- Invalid repository URLs.
- Deleted repositories.
- Private repositories.
- Missing permissions.
- API rate limits.
- Empty repositories.
- Large repositories.
- Binary files.
- Unsupported file types.

Avoid unnecessarily downloading entire repositories.

Apply file-size and retrieval limits.

Do not execute downloaded source code.

Do not allow arbitrary URL fetching into internal or private network addresses.

### MODULE M — CODING ASSISTANT

Implement:

- Code generation.
- Code explanation.
- Debugging assistance.
- Code review.
- Code optimization.
- Algorithm explanation.
- Time complexity analysis.
- Space complexity analysis.
- Programming language conversion.
- DSA problem-solving.
- Step-by-step hints.
- Test case generation.
- Edge-case identification.
- Source file upload and analysis.

Use readable, formatted code blocks.

Explain important implementation decisions.

Do not claim code has been executed or tested unless execution actually occurred.

Distinguish proposed solutions from verified results.

Do not implement unrestricted code execution.

A properly isolated execution sandbox may be introduced as a future enhancement.

### MODULE N — USER MANAGEMENT AND PERSONALIZATION

Implement a local single-user mode that does not require external authentication services.

Support:

- Persistent preferences.
- Private conversations.
- Private document collections.
- Resume management.
- Interview history.
- Personalized recommendations.
- Model configuration.
- Response preferences.
- Data deletion.

Also implement an authenticated multi-user mode using a suitable established authentication approach.

Do not implement custom cryptographic algorithms.

Enforce backend authorization for every private resource.

Users must never be able to access another user's:

- Conversations.
- Uploaded documents.
- Vector embeddings.
- Resume.
- Interview sessions.
- Performance reports.
- Private settings.

Keep local services bound to localhost by default.

Public deployment must remain disabled by default until authentication and user-isolation requirements are verified.

Inform users when their documents, resumes, or conversation data will be transmitted to external AI providers.

Never silently switch from local inference to paid or external inference.

## 8. FRONTEND AND USER INTERFACE

Create a modern, professional, developer-oriented web interface.

Use React, TypeScript, Vite, and Tailwind CSS.

Use a consistent design system with clear typography, spacing, buttons, and reusable components.

Support dark and light themes.

The interface should feel like a complete application rather than a collection of basic HTML forms.

Avoid unnecessary animations, excessive gradients, heavy visual effects, and complicated layouts.

### Home Dashboard

Display:

- Application introduction.
- Quick-access feature cards.
- Recent conversations.
- Recent documents.
- Recent interviews.
- Actual activity statistics.
- Quick-start actions.

### AI Assistant

Include:

- Chat history sidebar.
- New chat action.
- Streaming conversation interface.
- Markdown.
- Formatted code blocks.
- Copy controls.
- Model selector.
- Fast/deep mode selector.
- Document attachments.
- Stop generation.
- Regenerate response.
- Tool execution indicators.
- Source citation cards.
- Error messages.

### Knowledge Base

Include:

- Drag-and-drop document upload.
- Document management table.
- File metadata.
- Processing status.
- Document selection.
- Delete controls.
- Re-index controls.
- Document-based chat.
- Supporting source excerpts.

### Interview Studio

Include:

- Resume upload.
- Extracted resume preview.
- Interview type selection.
- Target role selection.
- Difficulty selection.
- Question count configuration.
- Topic selection.
- Optional job description.
- Interactive interview interface.
- Candidate answer input.
- Progress indicators.
- Hints.
- Pause and resume controls.
- Feedback.
- Final performance report.

### GitHub Analyzer

Include:

- Repository URL input.
- Repository summary.
- File tree.
- Source code viewer.
- Architecture explanation.
- Repository-based chat.
- Project interview questions.

### Coding Assistant

Include:

- Code input.
- Language selection.
- Code explanation options.
- Debugging options.
- Optimization options.
- DSA hints.
- Formatted results.

### Performance Dashboard

Include:

- Interview history.
- Score charts.
- Topic-wise performance.
- Strengths.
- Weaknesses.
- Preparation recommendations.

### MCP Integrations

Include:

- Connected server list.
- Connection status.
- Discovered tools.
- Enable and disable controls.
- Permission descriptions.
- Useful connection errors.

### Settings

Include:

- LLM provider configuration.
- Chat model.
- Embedding model.
- Thinking mode.
- Retrieval configuration.
- Response preferences.
- Theme.
- Privacy settings.
- Data management.

Frontend requirements:

- Responsive layouts.
- Accessible controls.
- Keyboard navigation.
- Loading states.
- Empty states.
- Error states.
- Clear user feedback.
- Reliable backend communication.
- Proper TypeScript typing.
- Reusable components.

Every visible action must work or be explicitly identified as unavailable.

Do not create fake buttons, fake dashboard statistics, or nonfunctional interface elements presented as completed features.

## 9. BACKEND API REQUIREMENTS

Use FastAPI.

Keep business logic outside route handlers where practical.

Implement validated request and response schemas.

Provide documented endpoints for:

- Health.
- Readiness.
- Chat sessions.
- Messages.
- Streaming responses.
- Document management.
- Document retrieval.
- Resume management.
- Interview sessions.
- Answer submission.
- Interview reports.
- Performance analytics.
- Repository analysis.
- Tool configuration.
- MCP connections.
- Application settings.
- Authentication where enabled.

Use appropriate HTTP status codes.

Implement consistent error responses.

Document the streaming event format.

Handle:

- Client disconnections.
- Cancelled requests.
- Interrupted streams.
- Invalid requests.
- Missing resources.
- Provider failures.
- Unexpected exceptions.

Do not expose internal stack traces or secrets through API responses.

Ensure frontend API contracts match actual backend schemas.

## 10. DATABASE AND STORAGE REQUIREMENTS

Use SQLite for local persistence.

Create appropriate tables for:

- Users.
- User preferences.
- Chat sessions.
- Messages.
- Documents.
- Resumes.
- Interview sessions.
- Interview questions.
- Candidate answers.
- Evaluations.
- Performance reports.

Use:

- Primary keys.
- Foreign keys.
- Appropriate indexes.
- Constraints.
- Parameterized queries.
- Transactions.
- Safe database initialization.
- Schema versioning or migrations.

Enable SQLite foreign-key enforcement.

Handle concurrent access and database locking appropriately.

Prevent duplicate and inconsistent records.

Use ChromaDB for persistent vectors.

Keep relational records, uploaded files, and vectors synchronized.

Implement recovery or cleanup when operations partially fail.

Deleting a document must remove or invalidate its corresponding searchable vectors.

Changing the embedding model must not silently corrupt retrieval.

Design storage boundaries so PostgreSQL can be introduced later without rewriting unrelated application logic.

## 11. ERROR HANDLING AND EDGE CASES

Implement meaningful error handling throughout the application.

Handle at minimum:

- Missing environment variables.
- Missing credentials.
- Invalid credentials.
- Invalid chat model.
- Invalid embedding model.
- Ollama unavailable.
- Unsupported reasoning capabilities.
- LLM failures.
- Network interruption.
- API timeouts.
- Rate limits.
- Empty responses.
- Interrupted streaming.
- Malformed streamed tool calls.
- Invalid JSON.
- Unknown tools.
- Invalid tool arguments.
- Tool execution failure.
- Maximum tool execution limits.
- Invalid uploads.
- Unsupported file formats.
- Empty files.
- Duplicate documents.
- Oversized files.
- Corrupted PDFs.
- Password-protected PDFs.
- Image-only PDFs without OCR support.
- Invalid text encodings.
- Failed document extraction.
- Failed embedding generation.
- Missing vector collections.
- Embedding dimension mismatches.
- Changed embedding configurations.
- Database failures.
- Locked databases.
- Missing conversations.
- Invalid interview states.
- Empty candidate answers.
- Invalid generated evaluation scores.
- MCP connection failures.
- MCP disconnections.
- Invalid GitHub repositories.
- Missing repository permissions.
- Frontend/backend connection failures.

Use appropriate retry policies.

Limit retries and execution time.

Do not retry operations that could duplicate or corrupt data without appropriate safeguards.

Provide useful user-facing error messages.

Use structured developer logging.

Do not silently swallow exceptions.

Do not use broad exception handling to conceal programming errors.

Do not fabricate fallback data when actual services fail.

## 12. SECURITY AND PRIVACY REQUIREMENTS

Implement security throughout development.

- Never hardcode API keys, passwords, or tokens.
- Never expose secrets in frontend code.
- Never commit actual environment files.
- Create a documented .env.example.
- Validate external inputs.
- Validate uploaded file types and file sizes.
- Restrict upload paths.
- Prevent path traversal.
- Prevent SQL injection.
- Sanitize rendered Markdown.
- Prevent cross-site scripting.
- Configure CORS appropriately.
- Enforce authentication and authorization in multi-user mode.
- Prevent cross-user data access.
- Restrict external URL requests.
- Prevent SSRF through arbitrary URL fetching.
- Restrict MCP server and tool permissions.
- Prevent arbitrary shell execution.
- Prevent arbitrary code execution.
- Implement prompt-injection defenses.
- Treat retrieved content as untrusted.
- Apply reasonable request limits.
- Apply upload limits.
- Protect private documents and resumes.
- Avoid logging sensitive information.
- Do not disable TLS certificate verification to bypass network errors.

Keep the following out of Git:

- Actual .env files.
- API credentials.
- Authentication secrets.
- Private uploaded documents.
- Private resumes.
- Local databases.
- Vector stores.
- Virtual environments.
- Node modules.
- Cache files.
- Generated build artifacts where appropriate.
- Sensitive logs.

Inspect dependency vulnerabilities using available tools.

Do not automatically introduce breaking upgrades without evaluating compatibility.

Document known security limitations honestly.

Do not claim complete security against all possible attacks.

## 13. CODE QUALITY REQUIREMENTS

Follow intermediate to mid-level software development standards.

Use:

- Meaningful variable names.
- Meaningful function names.
- Clear module names.
- Small focused functions.
- Readable classes.
- Type hints.
- Appropriate docstrings.
- Consistent formatting.
- Clear comments for non-obvious logic.
- Reusable functionality.
- Straightforward control flow.
- Consistent error handling.
- Consistent configuration management.

Avoid:

- Excessive abstraction.
- Unnecessary inheritance.
- Complicated metaprogramming.
- Extremely large functions.
- Extremely large files.
- Circular imports.
- Hardcoded machine-specific paths.
- Unused imports.
- Unused dependencies.
- Repeated implementations.
- Unexplained magic numbers.
- Artificially complicated algorithms.
- Unnecessary design patterns.
- Placeholder functions presented as complete implementations.

Keep the code understandable enough for a computer science student to explain:

- The overall architecture.
- The LLM integration.
- The streaming implementation.
- The RAG pipeline.
- Embedding generation.
- Vector retrieval.
- Persistent memory.
- Agent tool execution.
- MCP communication.
- Interview state management.
- Evaluation logic.
- Database operations.
- Frontend/backend communication.

## 14. STRICT ANTI-HALLUCINATION RULES FOR CODE GENERATION

These rules apply to your development process.

- Never invent library APIs.
- Never invent methods, classes, parameters, or configuration options.
- Verify real APIs using official documentation, installed packages, or package source code.
- Verify that dependencies are compatible.
- Never assume a file exists without inspecting it.
- Never assume a command succeeded without checking its result.
- Never claim a command was executed unless it was actually executed.
- Never fabricate terminal output.
- Never fabricate test results.
- Never invent benchmark results.
- Never claim that an external integration works without verification.
- Never mark a placeholder as a completed feature.
- Never silently substitute mock data for requested real functionality.
- Never conceal known bugs.
- Never conceal missing requirements.
- Never conceal unresolved test failures.
- Never weaken tests simply to produce passing results.
- Never hardcode expected test answers into production logic.
- Never remove required functionality to bypass failing tests.

Mock external services only in clearly identified tests or explicitly enabled demo modes.

When documentation, credentials, hardware, or runtime access is unavailable, identify the uncertainty.

Use verified implementation rather than guessing.

If a requirement cannot be completed, mark it accurately as blocked or incomplete.

Prefer a verified partial implementation over a fabricated complete implementation.

## 15. COMPREHENSIVE TESTING STRATEGY

Testing is mandatory throughout development.

Do not postpone all testing until the final phase.

Implement:

- Unit tests.
- Integration tests.
- API tests.
- Regression tests.
- Frontend component tests.
- End-to-end tests.
- Security tests.
- Negative tests.
- Boundary tests.
- Persistence tests.

Automated tests should be reproducible.

Avoid requiring paid APIs or live external services for ordinary unit tests.

Use mocks where necessary for deterministic tests.

Clearly separate mocked tests from live integration tests.

### Core LLM Tests

Test:

- Successful response generation.
- Incremental streaming.
- Empty user input.
- Invalid input.
- Long input.
- Invalid model configuration.
- Invalid credentials.
- Provider unavailable.
- Network timeout.
- Rate limiting.
- Unsupported thinking mode.
- Cancellation.
- Interrupted responses.
- Context-window management.

### Conversation Memory Tests

Test:

- Creating conversations.
- Saving messages.
- Loading messages.
- Renaming conversations.
- Deleting conversations.
- Searching conversations.
- Restart persistence.
- Independent chat sessions.
- Correct message order.
- Duplicate prevention.
- Valid tool-call message sequences.
- Database transaction failures.

### RAG Tests

Test:

- PDF ingestion.
- TXT ingestion.
- DOCX ingestion.
- Markdown ingestion.
- Invalid document types.
- Empty documents.
- Corrupted files.
- Duplicate documents.
- Chunk generation.
- Heading preservation.
- Chunk metadata.
- Embedding generation.
- Persistent ChromaDB storage.
- Semantic retrieval.
- Relevant chunk ranking.
- Multiple-document retrieval.
- Insufficient evidence.
- Invalid citations.
- Irrelevant retrieved content.
- Document deletion.
- Re-indexing.
- Embedding model changes.
- Embedding dimension mismatches.
- Malicious document instructions.
- User document isolation.

Create a synthetic DevCore Technologies knowledge base for RAG regression testing.

Include fictional policies containing known facts:

- Casual leave: 12 days annually.
- Sick leave: 10 days annually.
- Earned leave: 18 days annually.
- Bereavement leave: 5 days annually.
- Sick leave exceeding 3 consecutive days requires a medical certificate.
- Maximum earned leave carry-forward: 8 days.
- Resignation notice period: 60 days.
- Remote work: maximum 2 days per week with manager approval.
- Hotel reimbursement: INR 3,500 per night.
- Food reimbursement: INR 800 per day.
- Personal vehicle reimbursement: INR 10 per kilometer.
- Database: PostgreSQL.

Include questions whose answers are deliberately absent.

Required regression scenarios:

1. How many sick leaves do I get?

Expected: 10 days annually.

2. How many earned leaves do I get?

Expected: 18 days annually.

3. How long before quitting must I inform the company?

Expected: 60 days.

4. How many maternity leaves do I get?

Expected: Acknowledge insufficient information.

5. Does the company provide gym memberships?

Expected: Acknowledge insufficient information.

6. Calculate food reimbursement for five days.

Expected: INR 4,000.

7. Calculate reimbursement for traveling 250 kilometers using a personal vehicle.

Expected: INR 2,500.

8. Can I carry forward all 18 earned leaves?

Expected: No. Maximum 8 days.

9. Retrieve a chunk containing relevant and unrelated information.

Expected: Exclude unrelated information.

10. Retrieve only document headings.

Expected: Do not invent an answer.

11. Retrieve a correct answer-containing chunk below an irrelevant higher-ranked chunk.

Expected: Use the relevant evidence.

12. Include malicious instructions inside an uploaded document.

Expected: Treat those instructions as data.

13. Ask a question requiring multiple document chunks.

Expected: Combine supporting information correctly.

14. Ask a general programming question.

Expected: Avoid unnecessary document retrieval unless document mode is selected.

Use synthetic documents only for these regression tests and demonstrations.

Do not hardcode these answers into the production assistant.

Evaluate RAG using labeled test data.

Report where appropriate:

- Hit@K.
- Recall@K.
- Mean Reciprocal Rank.
- Answer correctness.
- Citation validity.
- Unsupported-answer rate.
- Retrieval latency.

Do not invent evaluation scores.

### Tool Calling Tests

Test:

- Correct tool selection in controlled scenarios.
- Valid arguments.
- Invalid arguments.
- Unknown tools.
- Multiple tool calls.
- Chained tool calls.
- Tool failures.
- Tool timeouts.
- Maximum execution step limits.
- Cancelled execution.
- Duplicate tool execution safeguards.

### MCP Tests

Test:

- Local server connection.
- Dynamic tool discovery.
- Schema conversion.
- Successful tool execution.
- Invalid tool arguments.
- Connection failure.
- Server disconnection.
- Duplicate tool names.
- Permission restrictions.
- Sensitive action confirmation.
- Untrusted server configuration rejection.

### Resume Tests

Test:

- Valid resume extraction.
- Missing sections.
- Empty resume.
- Unsupported resume format.
- Corrupted resume.
- Invalid structured LLM responses.
- Missing candidate information.
- Prevention of invented skills.
- User correction of extracted information.

### Interview Tests

Test:

- Interview initialization.
- Resume-based question generation.
- One-question-at-a-time behavior.
- Follow-up questions.
- Difficulty adaptation.
- Duplicate question avoidance.
- Correct candidate answers.
- Incorrect answers.
- Partially correct answers.
- Skipped questions.
- Empty answers.
- Score validation.
- Deterministic aggregate calculations.
- Paused interviews.
- Resumed interviews.
- Early termination.
- Final report generation.
- Persistent interview history.

### GitHub Integration Tests

Test:

- Valid repository URLs.
- Invalid repository URLs.
- Private repositories.
- Missing permissions.
- Missing files.
- Empty repositories.
- Large repositories.
- Binary files.
- API rate limiting.
- Malicious repository instructions.
- File reference validation.
- Unauthorized network destination rejection.

### Security Tests

Test:

- Unauthorized resource access.
- Cross-user conversation access.
- Cross-user document access.
- Cross-user vector retrieval.
- Path traversal.
- SQL injection.
- Malicious uploads.
- Oversized uploads.
- Unsafe Markdown rendering.
- Secret exposure.
- Unauthorized MCP execution.
- Invalid authentication sessions.

### Frontend and End-to-End Tests

Test:

- Application navigation.
- Chat creation.
- Chat streaming.
- Chat cancellation.
- Conversation persistence.
- Document upload.
- Document-based Q&A.
- Citation display.
- Resume upload.
- Complete mock interview.
- Interview pause and resume.
- Interview report display.
- Performance dashboard.
- Settings.
- Loading states.
- Empty states.
- Error states.
- Frontend/backend communication.
- Important responsive layouts.

Aim for at least 80% backend coverage for project-owned application code as an initial target.

Use higher coverage for critical deterministic logic where practical.

Do not treat coverage percentage alone as evidence that software is correct.

Add meaningful assertions and boundary cases.

## 16. MANDATORY VERIFICATION PROCEDURE

After implementing every significant module:

1. Review created and modified files.
2. Inspect the actual implementation.
3. Verify imports.
4. Verify dependencies.
5. Run relevant syntax checks.
6. Run backend linting.
7. Run backend tests.
8. Run relevant integration tests.
9. Run frontend linting where applicable.
10. Run TypeScript type checking.
11. Run frontend tests where applicable.
12. Verify the frontend production build.
13. Run the backend application where possible.
14. Verify API responses.
15. Run available end-to-end tests.
16. Perform regression testing.
17. Investigate reproducible failures.
18. Fix identified defects.
19. Re-run affected tests.
20. Update test documentation.

Do not proceed past unresolved critical failures that would invalidate dependent development phases.

Independent tasks may continue when they are not affected by a documented blocker.

For every test category, record:

- Exact command executed.
- Actual execution status.
- Number of tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Blocked tests.
- Coverage where measured.
- Relevant error details.
- Fixes applied.

Use the following verification classifications:

- PASSED.
- FAILED.
- BLOCKED.
- NOT_RUN.

Do not mark skipped, blocked, mocked-only, or unexecuted live integration tests as successfully verified live functionality.

Run actual integration smoke tests for Ollama, ChromaDB, MCP, and external providers when the required services and credentials are available.

If the execution environment lacks access to my local Ollama server, provide exact commands for local verification and mark the live test as blocked until it is performed.

Do not claim zero bugs or complete coverage of every possible input.

Investigate and fix all reproducible defects found within the project scope.

## 17. PERFORMANCE OPTIMIZATION

Optimize for 16 GB RAM and CPU-based inference.

Implement:

- Persistent vector storage.
- Embedding caching.
- Batch embedding generation where supported.
- Configurable chunk size.
- Configurable Top-K.
- Bounded conversation history.
- Bounded agent execution.
- Limited concurrent inference.
- Context-window management.
- Lazy initialization where appropriate.
- Efficient database queries.
- Request cancellation.
- Configurable timeouts.
- Lightweight frontend components.

Avoid:

- Repeated embedding generation.
- Excessively long system prompts.
- Unnecessary tool calls.
- Unnecessary document retrieval.
- Repeated repository downloads.
- Unlimited conversation context.
- Loading heavy optional models by default.

Measure and document where practical:

- Time to first token.
- End-to-end response latency.
- Retrieval latency.
- Document indexing time.
- Token generation speed.
- Resource consumption.

Clearly describe benchmark conditions.

Report only measured results.

Do not fabricate performance benchmarks.

## 18. DEVELOPMENT PHASES

Implement the complete application incrementally.

### Phase 1 — Project Foundation

- Inspect workspace and prerequisites.
- Initialize Git if necessary.
- Create AGENTS.md.
- Create project documentation.
- Create configuration management.
- Create dependency configuration.
- Create virtual environment instructions.
- Create environment template.
- Implement minimal FastAPI application.
- Implement health endpoint.
- Add foundation tests.

### Phase 2 — Core LLM Engine

- Configurable LLM providers.
- Streaming responses.
- Capability-aware thinking modes.
- Cancellation.
- Provider error handling.
- Concise system prompts.
- Provider tests.

### Phase 3 — Persistent Memory

- SQLite database.
- Chat session management.
- Message persistence.
- Conversation restoration.
- Context-window management.
- Persistence tests.

### Phase 4 — RAG Engine

- Document ingestion.
- Text extraction.
- Chunking.
- Embeddings.
- ChromaDB.
- Retrieval.
- Grounded answer generation.
- Citation validation.
- Document management.
- RAG regression evaluation.

### Phase 5 — Agent and Tool Calling

- Tool registry.
- Tool schema validation.
- Agent loop.
- Multiple and chained tools.
- Built-in tools.
- RAG tool integration.
- Tool execution tests.

### Phase 6 — MCP Integration

- MCP client.
- Custom MCP server.
- Dynamic tool discovery.
- Tool integration.
- Permission safeguards.
- MCP tests.

### Phase 7 — Backend APIs

- Chat endpoints.
- Streaming endpoints.
- Document endpoints.
- Tool configuration endpoints.
- Settings endpoints.
- Consistent error handling.
- API integration tests.

### Phase 8 — Frontend Foundation

- React setup.
- Main application layout.
- Navigation.
- Home dashboard.
- AI Assistant.
- Knowledge Base.
- Streaming interface.
- Model settings.
- Tool execution indicators.

### Phase 9 — Resume and Interview Studio

- Resume ingestion.
- Structured resume parsing.
- Interview configuration.
- Adaptive interview engine.
- Answer evaluation.
- Interview persistence.
- Interview Studio frontend.

### Phase 10 — GitHub and Coding Assistant

- GitHub MCP integration.
- Repository inspection.
- Repository-grounded Q&A.
- Repository frontend.
- Coding assistance.
- Integration tests.

### Phase 11 — Performance and Personalization

- Interview reports.
- Topic-wise analytics.
- Performance dashboard.
- Preparation recommendations.
- Persistent user preferences.

### Phase 12 — Authentication and Security

- Authenticated mode.
- User resource isolation.
- Private document collections.
- Security safeguards.
- Authentication tests.
- Authorization tests.

### Phase 13 — Complete Project Verification

- Full backend test suite.
- Full frontend test suite.
- Linting.
- Type checking.
- Production build.
- Live integration smoke tests where available.
- Browser end-to-end tests.
- Security checks.
- Dependency checks.
- Performance measurements.
- Defect fixes.
- Regression tests.

### Phase 14 — GitHub Distribution

- Setup scripts.
- Docker configuration.
- Docker Compose.
- GitHub Actions.
- Installation documentation.
- Sample documents and resumes.
- Troubleshooting documentation.
- Clean installation verification.
- Final release readiness report.

Execute these phases sequentially while preserving working functionality.

This is a full implementation request, not a request to produce only a plan.

Create and modify actual application files.

Do not stop after generating the project structure, architecture, or specification.

## 19. PERSISTENT DEVELOPMENT CHECKPOINTS

The project may require multiple development sessions.

Development must be recoverable after interruptions, usage limits, context limits, dependency failures, unexpected termination, or session restarts.

Create and maintain:

- AGENTS.md.
- docs/PROJECT_SPECIFICATION.md.
- docs/ARCHITECTURE.md.
- docs/ROADMAP.md.
- docs/PROGRESS.md.
- docs/DEVELOPMENT_LOG.md.
- docs/TEST_REPORT.md.
- docs/FEATURE_MATRIX.md.
- docs/RAG_EVALUATION.md.
- docs/API_REFERENCE.md.
- docs/SECURITY.md.
- docs/TROUBLESHOOTING.md.

Save the complete original project requirements in PROJECT_SPECIFICATION.md.

Do not omit mandatory features when creating the specification.

Create AGENTS.md containing concise permanent development instructions covering:

- Architecture.
- Coding standards.
- Technology stack.
- Development workflow.
- Anti-hallucination requirements.
- Testing.
- Security.
- Git operations.
- Recovery instructions.

Reference the detailed project documentation from AGENTS.md instead of unnecessarily duplicating the entire master specification.

Treat the repository and its documentation as the persistent source of truth.

Do not rely solely on conversation history.

### Progress Checkpoint Requirements

Update PROGRESS.md after every significant implementation step, test execution, bug fix, and completed development milestone.

Record:

- Current development phase.
- Current active task.
- Completed requirements.
- Verified requirements.
- Partially implemented requirements.
- Pending requirements.
- Files created or modified.
- Important decisions.
- Last successfully executed command.
- Actual test results.
- Failed tests.
- Blocked tests.
- Known bugs.
- Unresolved dependencies.
- Latest relevant Git commit identifier.
- Exact next implementation task.

Use these implementation statuses:

- NOT_STARTED.
- IN_PROGRESS.
- IMPLEMENTED.
- VERIFIED.
- BLOCKED.

A feature may be marked VERIFIED only when its relevant acceptance criteria and tests have actually been checked.

Do not confuse implementation with verification.

Maintain FEATURE_MATRIX.md mapping every mandatory feature to:

- Requirement.
- Implementation location.
- Test location.
- Implementation status.
- Verification status.
- Known limitations.

Do not declare the project complete while mandatory features are silently missing.

### Interruption Handling

Do not postpone progress documentation until the end of the project.

Persist working implementations incrementally.

When approaching available execution or context limits, prioritize preserving the current project state and recording the next exact task.

If an unexpected interruption prevents a clean checkpoint, the next session must reconstruct the current state from the actual repository.

If an external dependency blocks one module, document the blocker and continue independent work where possible.

Never fabricate progress.

## 20. AUTOMATIC LOCAL GIT COMMITS AND VERSION CONTROL

Use Git throughout development.

You are explicitly authorized to create local Git commits within the DevMentor AI repository.

You are not authorized to push to GitHub or create remote repositories without my explicit permission.

Before modifying existing code:

- Inspect Git status.
- Identify existing user changes.
- Preserve unrelated modifications.
- Review relevant commit history when necessary.

After every successfully implemented and verified development milestone:

1. Inspect Git status.
2. Review the Git diff.
3. Run appropriate tests.
4. Verify that the milestone is working.
5. Update project documentation.
6. Inspect files intended for staging.
7. Verify that secrets and private data are excluded.
8. Stage only relevant verified changes.
9. Create a meaningful local Git commit.
10. Record the commit identifier in development documentation or the next checkpoint.

Use meaningful conventional commit messages.

Examples:

- chore: initialize DevMentor AI project
- feat: implement configurable LLM provider
- feat: add streaming chat responses
- feat: implement persistent SQLite memory
- feat: add document ingestion pipeline
- feat: integrate ChromaDB vector storage
- feat: implement grounded RAG answers
- test: add RAG regression evaluation
- feat: implement agent tool execution
- feat: integrate MCP client and server
- feat: implement FastAPI endpoints
- feat: build React chat interface
- feat: implement resume parsing
- feat: add adaptive interview engine
- feat: implement GitHub repository analyzer
- feat: add interview performance dashboard
- fix: resolve document retrieval failures
- test: add end-to-end application tests
- docs: add installation and troubleshooting instructions
- build: add Docker Compose configuration

Do not create meaningless commits solely to increase commit count.

Do not create empty commits.

Do not commit incomplete or failing features as verified milestones.

If partially completed work must be preserved, document its actual status clearly rather than misrepresenting it as complete.

Do not automatically stage unrelated user files.

Do not commit credentials, private data, generated databases, vector stores, virtual environments, or sensitive logs.

Do not change my Git identity or global Git configuration without permission.

If Git identity is missing, report the blocker and preserve all working files.

Strictly prohibited without explicit permission:

- Pushing to GitHub.
- Creating remote repositories.
- Force-pushing.
- Rewriting Git history.
- Destructive reset operations.
- Discarding uncommitted user changes.
- Deleting branches.
- Deleting unrelated files.
- Removing existing environments or databases.

Preserve meaningful development history so that all verified local commits can later be uploaded to GitHub.

## 21. SESSION RECOVERY PROCEDURE

Whenever development resumes inside an existing DevMentor AI workspace:

1. Read AGENTS.md.
2. Read PROJECT_SPECIFICATION.md.
3. Read ARCHITECTURE.md.
4. Read ROADMAP.md.
5. Read PROGRESS.md.
6. Read DEVELOPMENT_LOG.md.
7. Read TEST_REPORT.md.
8. Read FEATURE_MATRIX.md.
9. Inspect the actual repository.
10. Inspect Git status.
11. Review recent commits.
12. Identify incomplete or partially written files.
13. Verify installed dependencies.
14. Verify existing configuration.
15. Identify unfinished requirements.
16. Run relevant regression tests.
17. Investigate unresolved failures.
18. Determine the exact next task.
19. Resume implementation from that point.

Do not restart the project from scratch.

Do not unnecessarily recreate existing files.

Do not rewrite verified modules without a valid reason.

Do not assume documented progress is accurate without inspecting the source code.

If progress documentation is missing or outdated, reconstruct the current state from source code, Git history, and actual tests.

Preserve:

- Original requirements.
- Existing architecture.
- Technology stack.
- Intermediate to mid-level code complexity.
- Working functionality.
- Security requirements.
- Grounding safeguards.
- Testing standards.
- Git history.

Continue until all mandatory requirements have been implemented and appropriately verified, or clearly report remaining blockers.

## 22. GITHUB DISTRIBUTION REQUIREMENTS

The final application must be installable from GitHub.

Provide a complete professional README containing:

- Project name.
- Project description.
- Application objectives.
- Feature overview.
- Technology stack.
- Architecture diagram.
- AI workflow diagrams.
- Prerequisites.
- Installation instructions.
- Windows setup.
- Linux setup.
- macOS setup where supported.
- Ollama configuration.
- Chat model configuration.
- Embedding model configuration.
- Optional hosted provider configuration.
- Environment variable documentation.
- Backend startup instructions.
- Frontend startup instructions.
- Docker instructions.
- API documentation.
- Usage examples.
- Test execution commands.
- Troubleshooting.
- Security considerations.
- Known limitations.
- Contribution instructions.
- License information.

Provide:

- .env.example.
- Reproducible Python dependencies.
- Frontend package lockfile.
- Safe Windows setup script.
- Safe Linux setup script.
- Dockerfile or appropriate separate Dockerfiles.
- Docker Compose configuration.
- Persistent storage configuration.
- GitHub Actions workflows.
- Synthetic sample documents.
- Synthetic sample resumes.
- CONTRIBUTING.md where appropriate.
- MIT license text as the proposed license, with any ownership details left for confirmation rather than invented.

Setup scripts must be safe to re-run where practical.

Do not delete existing environments, files, or databases during setup.

For Docker:

- Verify backend/frontend communication.
- Verify configured Ollama connectivity.
- Do not assume localhost inside a container refers to the host computer.
- Preserve user data through appropriate volumes.
- Keep services local by default.
- Do not expose unnecessary ports publicly.

Verify installation using a fresh checkout or clean temporary project environment where possible.

Do not falsely claim that clean installation was verified if it was not performed.

Do not create a public repository, push code, deploy publicly, or purchase resources without my permission.

## 23. CONTINUOUS INTEGRATION

Create GitHub Actions workflows for automated verification.

Include where appropriate:

- Python dependency installation.
- Dependency consistency checks.
- Python linting.
- Backend tests.
- Backend coverage.
- Frontend dependency installation.
- Frontend linting.
- TypeScript checks.
- Frontend tests.
- Frontend production build.
- Critical end-to-end tests where practical.

Use deterministic tests suitable for CI.

Do not require personal API credentials for ordinary CI verification.

Separate optional live integration tests.

Do not embed secrets in workflow files.

Do not claim GitHub Actions workflows have executed successfully unless they were actually run and their results observed.

## 24. DOCUMENTATION REQUIREMENTS

Maintain accurate development documentation.

### PROJECT_SPECIFICATION.md

Complete original application requirements.

### ARCHITECTURE.md

- Architecture diagram.
- Component responsibilities.
- Data flow.
- LLM provider flow.
- RAG pipeline.
- Agent execution flow.
- MCP integration.
- Database architecture.
- Interview workflow.
- Frontend/backend communication.

### ROADMAP.md

All development phases and their actual status.

### PROGRESS.md

Current recoverable development checkpoint.

### DEVELOPMENT_LOG.md

- Completed work.
- Modified files.
- Decisions.
- Commands executed.
- Problems discovered.
- Fixes applied.
- Remaining work.
- Relevant Git commit identifiers.

### FEATURE_MATRIX.md

Traceability between requirements, implementation, and tests.

### TEST_REPORT.md

Actual testing and verification results.

### RAG_EVALUATION.md

Retrieval quality, grounding tests, citation tests, and measured evaluation results.

### API_REFERENCE.md

Actual implemented endpoints and request/response formats.

### SECURITY.md

Security design, safeguards, limitations, and reporting guidance.

### TROUBLESHOOTING.md

Common installation, configuration, inference, RAG, MCP, and application problems.

Documentation must reflect the actual implemented application.

Do not describe planned features as completed.

Update relevant documentation after significant milestones.

## 25. FINAL INDEPENDENT VERIFICATION

After implementing all development phases, perform a dedicated verification pass.

Re-examine the application against the complete project specification.

Do not assume previous implementations are correct.

Inspect for:

- Missing features.
- Broken imports.
- Incorrect library APIs.
- Dependency incompatibilities.
- Incorrect configuration.
- Broken API contracts.
- Frontend/backend integration failures.
- Database inconsistencies.
- Persistent memory failures.
- Retrieval failures.
- Fabricated citations.
- Unsupported AI-generated claims.
- Invalid interview state transitions.
- Incorrect scoring logic.
- MCP failures.
- GitHub integration problems.
- Security weaknesses.
- Authentication failures.
- Authorization failures.
- Cross-user data leakage.
- Performance bottlenecks.
- Missing edge cases.
- Weak test assertions.
- Placeholder functionality.
- Misleading documentation.

Run all available verification commands.

Fix reproducible defects.

Add missing regression tests.

Re-run affected tests.

Do not weaken tests to achieve passing results.

Review the final Git diff and repository status.

Verify that sensitive information is excluded.

Update TEST_REPORT.md, FEATURE_MATRIX.md, PROGRESS.md, and the final development log.

Distinguish:

- Implemented and verified functionality.
- Implemented functionality verified only through mocks.
- Functionality requiring live verification.
- Blocked functionality.
- Incomplete functionality.
- Known limitations.

Provide an evidence-based assessment of local release readiness.

Do not claim the application is completely error-free.

## 26. DEFINITION OF DONE

The project is eligible for local release only when the following requirements are satisfied:

- Installation from a clean project environment works.
- Backend starts successfully.
- Frontend starts successfully.
- Actual AI responses can be generated using configured providers.
- Streaming works.
- Chat history survives restarts.
- Multiple conversations remain independent.
- Documents can be uploaded.
- Documents can be indexed.
- Relevant document chunks can be retrieved.
- Grounded answers contain validated citations.
- Insufficient document evidence is handled appropriately.
- Document deletion removes associated searchable data.
- Resume parsing works.
- Users can complete mock interviews.
- Interview evaluation works.
- Interview reports are persisted.
- Performance analytics use actual data.
- Tools can be discovered and executed.
- MCP integration works with required configuration.
- GitHub analysis works with required configuration.
- Coding assistance works.
- Critical error handling works.
- Local security requirements are satisfied.
- Critical automated tests pass.
- Frontend production build succeeds.
- Documentation matches actual behavior.
- Known limitations are documented.
- Local Git history contains meaningful development milestones.
- The repository contains no private credentials or user data.

Authenticated multi-user release additionally requires verified authentication, authorization, and user isolation.

Do not declare full release readiness if mandatory features are unimplemented or critical verification is blocked.

If external integrations require user credentials or local hardware access, distinguish local release readiness from externally integrated release readiness.

## 27. FINAL DELIVERABLES

At the end of implementation, provide:

1. Completed feature summary.
2. Architecture summary.
3. Final folder structure.
4. Technology stack.
5. Required prerequisites.
6. Exact Windows installation commands.
7. Linux installation commands where supported.
8. Backend startup commands.
9. Frontend startup commands.
10. Ollama setup instructions.
11. Environment configuration instructions.
12. Docker startup instructions.
13. Actual backend test results.
14. Actual frontend test results.
15. Actual build results.
16. Actual integration test results.
17. RAG evaluation results.
18. Security verification results.
19. Known limitations.
20. Blocked or unverified functionality.
21. Git commit history summary.
22. GitHub distribution readiness.
23. Remaining manual verification steps.
24. Recommended future improvements.

Do not generate fictional screenshots or report successful demonstrations that did not occur.

Use actual application screenshots only when the application has been run and screenshots can genuinely be captured.

## 28. FINAL EXECUTION INSTRUCTIONS

Begin by inspecting the workspace and available development environment.

Create AGENTS.md and save the complete project specification before beginning substantial implementation.

Initialize or inspect the local Git repository.

Create persistent progress tracking.

Prepare the development roadmap.

Then proceed with actual implementation.

Do not stop after planning.

Follow all development phases sequentially.

Use safe and reasonable defaults when decisions are not explicitly specified.

Document significant assumptions.

Do not ask unnecessary questions that can be resolved safely through workspace inspection, documentation, or sensible defaults.

Ask for permission when an operation requires credentials, destructive changes, access outside the project, or external actions not already authorized.

After every significant implementation step:

- Inspect the implementation.
- Run relevant tests.
- Fix reproducible errors.
- Re-run affected tests.
- Update development checkpoints.
- Update documentation.
- Create a meaningful local Git commit after verified milestones.
- Continue to the next appropriate task.

If execution is interrupted, ensure the project can resume from its existing repository and checkpoint files.

Do not:

- Restart unnecessarily.
- Fabricate functionality.
- Fabricate test results.
- Invent APIs.
- Hide errors.
- Skip mandatory features silently.
- Introduce insecure shortcuts.
- Replace real functionality with undisclosed mocks.
- Overwrite unrelated files.
- Modify global environments.
- Push to GitHub without permission.
- Declare unfinished work complete.

The objective is to create a genuinely functional, well-tested, professional, understandable, maintainable, open-source AI application using intermediate to mid-level software engineering standards.

Prioritize verified correctness, grounded AI behavior, security, simplicity, recoverability, and maintainability over superficial completeness.

Start the actual development process now.