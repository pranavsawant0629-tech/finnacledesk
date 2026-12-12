# Code Generation Plan - Module 2: RAG over the Handbook

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings with their start positions
- [x] Store matches with positions: list of (match, start_pos)
- [x] For each rule (current match):
  - [x] Extract rule_id from match.group(1) and title from match.group(2)
  - [x] Find text start: position after the heading line (after first newline after match.end())
  - [x] Find text end: start position of next heading, or end of document if this is the last rule
  - [x] Extract text slice and strip whitespace
  - [x] Build full_content: `f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with keys: rule_id, title, text, full_content
- [x] Return the list of rule dicts

**Why this approach:** Using `finditer()` gives us both the matched text (for rule_id and title) and positions (for slicing rule text). We iterate through matches, and for each one, slice the text between this heading and the next heading.

**Edge case handling:** If a rule has no text (next heading immediately follows), text will be empty string after strip(), which is correct per requirements.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `question_vector = embed_question(question)` to get the embedding
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Query Chroma: `results = collection.query(query_embeddings=[question_vector], n_results=TOP_K)`
- [x] Extract from results: `ids = results["ids"][0]`, `distances = results["distances"][0]`, `metadatas = results["metadatas"][0]`
- [x] Build passages list by zipping ids, distances, metadatas:
  - [x] For each (rule_id, distance, metadata) in zip:
    - [x] Calculate score: `score = max(0.0, 1.0 - distance)` if distance is not None else 0.0
    - [x] Create passage dict: copy all metadata fields, add "score" field
    - [x] Append to passages list
- [x] Sort passages by score descending
- [x] Return passages

**Why this approach:** Chroma's query returns parallel lists (one per query input). We access `[0]` because we pass a single query vector. Zipping the three lists together lets us build each passage dict with all its fields.

**Score calculation:** Cosine distance is in [0, 2] where 0 = identical. Score = 1 - distance maps to [1, -1], then `max(0.0, ...)` clamps to [0, 1]. A score of 1.0 means perfect match, 0.0 means unrelated.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply: `mentioned_ids = RULE_ID.findall(reply)`
- [x] Build set of valid IDs from passages: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Filter and deduplicate: iterate through mentioned_ids, keep only those in valid_ids, track seen IDs to avoid duplicates
- [x] Return filtered list preserving first-mention order

**Why this approach:** `RULE_ID.findall()` extracts all matches of the pattern `\b[A-Z]+-\d{3}\b` from the reply. We filter against the valid set to remove hallucinations, and use a tracking set to keep only first occurrence of each ID.

**Example:** Reply "Per FIN-099 and FIN-001, meals are covered (FIN-001)." with passages [FIN-001, FIN-003] → mentioned_ids = ["FIN-099", "FIN-001", "FIN-001"], valid = {FIN-001, FIN-003}, result = ["FIN-001"] (FIN-099 filtered, second FIN-001 deduplicated).

## Technical Details

**Regex patterns explained:**
- `RULE_ID_PATTERN = re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)` matches rule headings like "### **FIN-001 Meals**"
  - Group 1: `([A-Z]+-\d{3})` captures the rule ID (uppercase letters, hyphen, 3 digits)
  - Group 2: `(.+?)` captures the title (non-greedy to stop at the closing `**`)
- `RULE_ID = re.compile(r"\b[A-Z]+-\d{3}\b")` matches rule IDs in text with word boundaries

**Chroma query response format:**
```python
{
  "ids": [[id1, id2, ...]],           # nested: one list per query
  "distances": [[dist1, dist2, ...]],  # cosine distances
  "metadatas": [[meta1, meta2, ...]],  # dicts with rule_id, title, text, source
  "documents": [[doc1, doc2, ...]]     # full_content (not used in search())
}
```

**Text slicing in split_into_rules():**
If we have headings at positions 100, 500, 800, then:
- Rule 1 text: text[end_of_heading_1:500]
- Rule 2 text: text[end_of_heading_2:800]
- Rule 3 text: text[end_of_heading_3:]

We find the end of a heading by searching for newline after match.end().

## Estimated Code Size
- `split_into_rules()`: ~25-30 lines
- `search()`: ~20-25 lines
- `found_rule_ids()`: ~10-12 lines

Total: ~60-70 lines of implementation code.
