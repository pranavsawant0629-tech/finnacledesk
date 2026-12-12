# Requirements - Module 2: RAG over the Handbook

## Goal
Implement three functions to enable retrieval-augmented generation (RAG): parse the Finance handbook into searchable rules, find relevant rules using vector similarity, and ensure only real rule IDs (never hallucinated ones like FIN-099) appear as sources.

## Functional Requirements

### FR1: Parse handbook into individual rules
`split_into_rules(text)` parses the cleaned handbook markdown and returns a list of rule dicts, in handbook order. Each rule is identified by a heading that matches `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`). For each matched heading:
- Extract `rule_id` from group 1 (e.g., "FIN-001")
- Extract `title` from group 2 (e.g., "Meals")
- Extract `text`: all content from the end of this heading to the start of the next heading (any level), with leading/trailing whitespace trimmed
- Create `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` (this is what gets embedded)

Headings that don't match the pattern (like section headers) are skipped silently. If a rule has no text before the next heading, it's included with an empty text field.

**How tested:** Test "the_handbook_splits_into_its_12_rules" verifies the saved handbook produces exactly 12 rules with valid IDs. Test "each_rule_has_its_id_title_and_text" checks FIN-001 has title "Meals", contains "2,500", and doesn't contain "FIN-003" (proving text stops at the next heading).

### FR2: Search handbook by semantic similarity
`search(question)` finds the TOP_K (5) most relevant handbook passages for a question, ordered best-first. The function:
1. Calls `embed_question(question)` to convert the question to a vector
2. Calls `open_collection()` to get the Chroma collection
3. Queries the collection with the question vector to get the closest passages
4. For each result, creates a dict with fields from metadata (`rule_id`, `title`, `text`, `source`) plus `score`
5. Returns the list sorted by score descending (best match first)

The score is `max(0.0, 1.0 - distance)` where distance is the cosine distance from Chroma. This maps cosine distance (0-2 range) to similarity (0-1 range), where 1 means identical direction and 0 means unrelated. If a passage has no distance, assign score 0.0.

**How tested:** Test "the_closest_rule_comes_first" uses a fake embedder and verifies FIN-003 ranks first with score > 0.99 when the question vector matches it. Test "passages_are_best_first_with_all_their_fields" confirms results are sorted by score descending, scores are in [0, 1], and each passage has the required fields.

### FR3: Filter out hallucinated rule IDs
`found_rule_ids(reply, passages)` extracts rule IDs from Gemini's reply text, keeping only IDs that the search actually found, in the order the reply first mentions them. The function:
1. Finds all rule IDs in the reply using the `RULE_ID` pattern (`\b[A-Z]+-\d{3}\b`)
2. Creates a set of valid rule IDs from the passages list
3. Returns a list of IDs that appear in both, preserving the order of first mention in the reply, with no duplicates

This prevents hallucinated rule IDs (like FIN-099) from appearing as sources. Only rules the search found can be cited.

**How tested:** Test "only_rule_ids_the_search_found_are_kept" gives passages [FIN-001, FIN-003] and reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)." Result should be ["FIN-001"] only. Test "a_made_up_rule_is_never_shown_as_a_source" uses handler integration to verify FIN-099 doesn't appear in citations.

## Guardrails

### G1: Text extraction accuracy
Each rule's text must stop at the next heading, so no rule swallows the next one. The handbook has sections (## Expense rules) and rules (### FIN-001 Meals). A rule's text runs from its heading to the next heading of any level.

**How enforced:** Use regex to find heading positions, slice text between consecutive headings. Test verifies FIN-001 doesn't contain "FIN-003".

### G2: Score validity
Search scores must be in the range [0, 1], where 1 means perfect match and 0 means no match. Chroma returns cosine distance (0-2 range), so we convert and clamp.

**How enforced:** `score = max(0.0, min(1.0, 1.0 - distance))` or simply `max(0.0, 1.0 - distance)` since normal cosine distances are ≤ 2. Test verifies all scores are between 0 and 1.

### G3: No hallucinated sources
The citations list must never include a rule ID that the search didn't find. `found_rule_ids()` is the gatekeeper: it's plain Python (no AI), and returns only IDs present in the passages list.

**How enforced:** Create a set from passages' rule_ids, filter reply IDs against this set. Tests verify FIN-099 is excluded when passages don't contain it.

### G4: No changes to given code
The download, embedding, and storage in `build_index.py`; the helpers `open_collection()` and `embed_question()` in `handbook_search.py`; `handler.py`, `main.py`, `ui/`; and the locked test file remain unchanged.

**How enforced:** Execution plan lists only the three functions changing. Checklist verifies given files are unchanged.

## Success Criteria

1. All tests in `tests/test_module2.py` pass (except the live test, which is skipped unless `RUN_LIVE=1`)
2. Running `uv run build_index.py` downloads/uses the handbook, splits it, embeds all rules, and ends with "Rules indexed: 12"
3. Running `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 in the reply, and the citations field lists only FIN-001 or other rules the reply actually mentions
4. Running `uv run ask.py "What does rule FIN-099 say?" --as E012` returns a reply but shows no citation for the hallucinated FIN-099
5. Running `uv run check.py` shows PASS for all checks
