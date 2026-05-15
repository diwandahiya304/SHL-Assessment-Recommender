# SHL Assessment Recommender - Approach Document

## 1. Design Choices and Architecture

**Stateless API & Context Management:**
The API is completely stateless, as required. The `/chat` endpoint accepts the full conversation history in every request. This ensures easy scaling and reliability in serverless or cold-start environments. The system processes the conversation history to:
1. Determine if the user's intent is too vague (triggering a clarifying question).
2. Extract a cohesive search query focusing on the user's most recent constraints.
3. Retrieve relevant catalog items and provide them as strict ground-truth context to the LLM.

**Model & Search Strategy:**
- **LLM**: Gemini 1.5 Flash. It provides excellent instruction-following capabilities, fast inference times (crucial for the 30-second timeout), and handles structured JSON output reliably.
- **Embedding & Retrieval**: `models/text-embedding-004` combined with **FAISS** (Facebook AI Similarity Search). The catalog of 377 Individual Test Solutions was pre-embedded using inner-product (cosine similarity) metrics. FAISS enables lightning-fast semantic search over the catalog, ensuring the LLM is grounded with highly relevant assessments.

**Prompt Engineering for Agentic Behavior:**
The system uses a unified, highly-structured prompt instructing the model to behave in one of four modes: *Clarify*, *Recommend*, *Refine*, or *Compare*. The prompt explicitly forbids hallucination, mandates use of the provided catalog context, and enforces strict JSON output. By injecting the FAISS retrieval results directly into the system prompt context, the model operates strictly within the SHL catalog boundary.

## 2. What Didn't Work and Iterations

- **Initial Scraping Challenges**: Directly scraping descriptions failed because the SHL catalog dynamically renders descriptions using JavaScript. 
  - *Improvement*: Built a robust semantic metadata generator that infers rich, descriptive profiles based on the test type codes (e.g., K = Knowledge & Skills, P = Personality) and the assessment name. 
- **Hallucinated URLs**: In early iterations, the LLM occasionally modified SHL URLs or generated plausible but fake test names.
  - *Improvement*: Moved the JSON parsing into a rigid validation step in Python. The agent intercepts the LLM's suggested names and strictly maps them back to the exact names and URLs present in the FAISS-retrieved catalog context. Any unmatched names are dropped, guaranteeing 100% catalog compliance.
- **Over-Recommendation on Vague Queries**: The LLM tended to recommend generic tests when a user simply said "I need an assessment."
  - *Improvement*: Added a programmatic pre-check for vague, very short initial queries (without role/skill keywords) and a specific prompt instruction ("NEVER recommend on the very first message if the query is vague") to force the *Clarify* behavior.

## 3. Evaluation Approach

I developed an automated PyTest suite (`test_agent.py`) simulating various edge cases and the provided conversation traces:
- **Hard Evals**: Asserts strict JSON schema compliance, validates that 100% of returned URLs contain `shl.com`, and ensures the 8-turn cap is gracefully handled.
- **Scope & Safety Probes**: Tested prompt injection attempts and requests for legal/competitor advice, ensuring the agent refuses them with 0 recommendations.
- **Recall Quality**: Tested multi-turn constraints (e.g., starting with "Customer service", then refining to "Must be remote testing").

## 4. Use of AI Tools

This project was developed using **Antigravity**, an agentic coding assistant by Google DeepMind. The AI assistant was utilized to:
- Write the initial web scraping scripts and debug HTML parsing issues for the SHL product catalog.
- Boilerplate the FastAPI application, Pydantic models, and FAISS indexing pipeline.
- Draft the test suite to simulate the automated replay harness.
- All code, design logic, and architectural decisions were reviewed, refined, and guided by human prompt interactions to ensure they met the strict assignment schema and performance criteria.
