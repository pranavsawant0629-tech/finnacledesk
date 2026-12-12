# Execution Plan - Module 2: RAG over the Handbook

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Current state:** Function raises `NotImplementedError`. The given code handles download, cleaning, embedding, and Chroma storage.

**Changes:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of this heading to start of next heading (or end of document)
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of rule dicts with keys: rule_id, title, text, full_content

**Why this order:** This is the first function in the RAG pipeline. The index can't be built until we can split the handbook into rules.

### 2. `handbook_search.py` - Implement `search()`
**Current state:** Function raises `NotImplementedError`. The given helpers `open_collection()` and `embed_question()` already work.

**Changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection: `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- Parse Chroma's response format (ids[0], distances[0], metadatas[0])
- Build result list: for each passage, copy metadata fields and add score = `max(0.0, 1.0 - distance)`
- Return passages sorted by score descending

**Why this order:** Search needs the index to exist (from step 1), so it comes second.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`.

**Changes:**
- Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text
- Build a set of valid rule IDs from the passages list: `{p["rule_id"] for p in passages}`
- Filter and deduplicate: keep IDs from reply that are in the valid set, preserving first-mention order
- Return filtered list

**Why this order:** This function depends on search results (passages) but doesn't require the index itself, so it can be implemented alongside search.

## Tests to Write

No new test files needed. The module provides complete test coverage in `tests/test_module2.py` (8 tests covering splitting, searching, scoring, filtering, and integration).

If time permits, I could add an extra test file to verify edge cases like:
- Handbook with no matching rules
- Rules with very long text
- Reply mentioning rules not in passages multiple times

But the locked tests already cover the requirements, so extra tests are optional.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` - all tests must pass except the live test (skipped)
2. **Index building:** `uv run build_index.py` - must end with "Rules indexed: 12"
3. **CLI test (valid rule):** `uv run ask.py "What is my meal limit?" --as E012` - must cite FIN-001
4. **CLI test (hallucinated rule):** `uv run ask.py "What does rule FIN-099 say?" --as E012` - must show no citation for FIN-099
5. **Integration check:** `uv run check.py` - all checks must pass

## What We Will Not Do

- **No changes to given code:** Download, embedding, and storage in `build_index.py`; `open_collection()` and `embed_question()` in `handbook_search.py`; `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py` remain unchanged
- **No new dependencies:** All required libraries (chromadb 1.5.9, google-genai, langsmith) are already in `pyproject.toml`
- **No conversation history yet:** Module 2 still handles single messages; history comes in Module 3
- **No embedding model changes:** Using gemini-embedding-2 as given, with task types RETRIEVAL_DOCUMENT (passages) and RETRIEVAL_QUERY (questions)
- **No index format changes:** ChromaDB with cosine distance metric as configured by the given code
- **No custom scoring algorithms:** Using the specified formula: score = 1 - cosine_distance, clamped to [0, 1]

## Work Units

This is one small-to-medium unit of work with three connected pieces:
1. **Parsing:** Parse markdown structure (~20-30 lines)
2. **Searching:** Call Chroma, format results (~25-35 lines)
3. **Filtering:** Extract and validate IDs (~10-15 lines)

Total estimated: ~60-80 lines of implementation code plus testing.
