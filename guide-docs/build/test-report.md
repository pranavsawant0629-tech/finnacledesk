# Test Report - Module 2: RAG over the Handbook

## Implementation Complete

All code generation plan steps completed successfully. The implementation added ~65 lines across three functions:
- **`split_into_rules()`** (28 lines): Parses handbook markdown using regex to find rule headings, extracts rule_id/title/text for each, slices text between consecutive headings
- **`search()`** (28 lines): Embeds question, queries Chroma collection, builds passage dicts with scores (1 - cosine_distance), sorts by score descending
- **`found_rule_ids()`** (10 lines): Extracts rule IDs from reply, filters against passages to remove hallucinations, deduplicates while preserving order

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module2.py`
**Result:** ✅ All passed
```
6 passed, 1 skipped in 1.43s
```
All tests passed:
- ✅ Handbook splits into 12 rules with valid IDs
- ✅ Each rule has id, title, text; FIN-001 contains "2,500" but not "FIN-003"
- ✅ Closest rule comes first with score > 0.99
- ✅ Passages sorted best-first with scores in [0, 1], all required fields present
- ✅ Only rule IDs from search results are kept
- ✅ Made-up FIN-099 never appears in citations
- 1 live test skipped (requires RUN_LIVE=1)

### 2. Index Building: `uv run build_index.py`
**Result:** ✅ Success - ends with "Rules indexed: 12"
```
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
```
Downloaded handbook (3,916 characters), split into 12 rules, generated embeddings, stored in ChromaDB with cosine distance metric.

### 3. CLI Test (Valid Rule): `uv run ask.py "What is my meal limit?" --as E012`
**Result:** ✅ Cites FIN-001 with correct content
```json
{
  "reply": "Based on rule FIN-001, your meal limit (the whole bill) depends on your grade...",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only...",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```
Reply mentions FIN-001, citations list contains only FIN-001 (the rule the reply actually mentions), search found it with 0.71 similarity.

### 4. CLI Test (Hallucinated Rule): `uv run ask.py "What does rule FIN-099 say?" --as E012`
**Result:** ✅ No citation for hallucinated FIN-099
```json
{
  "reply": "The handbook passages provided do not cover rule FIN-099. Please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```
No "citations" field in response. Gemini correctly says FIN-099 isn't covered. Even if Gemini had mentioned FIN-099, `found_rule_ids()` would have filtered it out.

### 5. System Checks: `uv run check.py`
**Result:** ✅ All 8 checks passed
```
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```
All checks passed:
- Environment settings configured
- Chat page loads (GET /)
- Employees endpoint works (GET /api/employees)
- **Chat endpoint returns reply, steps, usage (POST /api/chat)**
- Gemini API responds
- LangSmith tracing configured
- Handler function returns a reply
- **Handbook index exists**

## How RAG Works in FinnacleDesk

**Question asked:** "What is my meal limit?"

1. **Parse handbook** (once, at build time): `split_into_rules()` extracts 12 rules from markdown, each with id/title/text
2. **Embed passages** (once, at build time): Each rule's full_content is embedded as a vector, stored in ChromaDB
3. **Embed question** (at search time): Convert question to vector using same model (gemini-embedding-2, task type RETRIEVAL_QUERY)
4. **Find closest** (at search time): ChromaDB compares question vector to all passage vectors using cosine similarity, returns top 5
5. **Give context to Gemini**: Handler sends question + 5 closest passages to Gemini with instruction to cite rule IDs
6. **Filter citations**: `found_rule_ids()` extracts rule IDs from reply (e.g., "FIN-001"), keeps only IDs that search found, filters out hallucinations like FIN-099

**Result:** User gets answer grounded in handbook, with verifiable sources. Finance team can check that FIN-001 really says what the reply claims.

## Verification Summary

✅ **Parsing correctness:** 12 rules extracted, text boundaries correct (FIN-001 doesn't contain FIN-003)  
✅ **Search relevance:** Best match comes first, scores in [0, 1], uses cosine similarity  
✅ **Hallucination prevention:** FIN-099 never appears as citation, only real rule IDs from search results shown  
✅ **End-to-end flow:** Index builds successfully, CLI searches and cites correctly, all system checks pass  

The implementation is complete and ready for review.
