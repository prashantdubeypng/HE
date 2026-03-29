New Email
   ↓
Store RAW email (DB)
   ↓
Generate Summary (LLM)
   ↓
Generate Embedding (summary or full)
   ↓
Store embedding

----------------------------------

When querying:

New email
   ↓
Embed query
   ↓
Vector search → top K
   ↓
BM25 search → top K
   ↓
Merge + rerank
   ↓
Fetch FULL emails (not summaries)
   ↓
Build context
   ↓
LLM