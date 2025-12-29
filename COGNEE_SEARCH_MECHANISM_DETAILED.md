# Cognee Search Mechanism & Vector Store Embedding Strategy

## 🔍 Part 1: Cognee Search Flow - Cơ Chế Chuẩn Nhất

### Standard Search Call

```python
results = await cognee.search(
    query_text="GreenLife Mart ở đâu?",
    limit=10
)
```

---

## 📊 Complete Search Flow - 4 Phases

### PHASE 1: Query Preprocessing

```
┌─────────────────────────────────────────────────────────────┐
│  INPUT: query_text = "GreenLife Mart ở đâu?"                │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  STEP 1.1: Generate Query Embedding                          │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Using: nomic-embed-text (same model as data embedding)     │
│                                                             │
│  "GreenLife Mart ở đâu?"                                    │
│           ⬇️ (768-dimensional)                             │
│  [0.234, -0.456, 0.789, ..., 0.123]                        │
│  (query_vector)                                             │
│                                                             │
│  ✅ One embedding for entire query                          │
│     (NOT split into words)                                  │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  STEP 1.2: Analyze Query Intent (Optional)                  │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  - Is this a relationship query? (locate, connect, relate)  │
│  - Is this a semantic query? (meaning-based)                │
│  - Is this a graph traversal? (A → B → C path)              │
│                                                             │
│  "GreenLife Mart ở đâu?" → LOCATION QUERY                   │
│  (needs: Entity lookup + Graph traversal)                   │
│                                                             │
│  This determines which stores to query first                │
└─────────────────────────────────────────────────────────────┘
```

### PHASE 2: Multi-Store Search (Parallel)

```
┌─────────────────────────────────────────────────────────────┐
│                 VECTOR STORE SEARCH                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Launch parallel searches in ALL collections:              │
│                                                             │
│  1. Search: DocumentChunk_text                              │
│     ┌────────────────────────────────────────────────┐     │
│     │ Query Vector: [0.234, -0.456, ..., 0.123]      │     │
│     │                                                │     │
│     │ Algorithm: ANN (Approximate Nearest Neighbors) │     │
│     │ (LanceDB uses IVF + scalar quantization)      │     │
│     │                                                │     │
│     │ Compare with all 2 chunk vectors in table      │     │
│     │                                                │     │
│     │ chunk-uuid-001: [0.145, -0.234, ..., 0.567]  │     │
│     │   ↓ Cosine similarity                          │     │
│     │   Score: 0.87  ✅ MATCH                        │     │
│     │   Metadata: {document_id: doc-001, pos: 0}   │     │
│     │                                                │     │
│     │ chunk-uuid-002: [0.456, 0.123, ..., 0.234]   │     │
│     │   ↓ Cosine similarity                          │     │
│     │   Score: 0.65  ✅ MATCH (but lower)            │     │
│     │   Metadata: {document_id: doc-001, pos: 1}   │     │
│     │                                                │     │
│     │ Result: [chunk-001(0.87), chunk-002(0.65)]   │     │
│     └────────────────────────────────────────────────┘     │
│                                                             │
│  2. Search: Entity_name                                     │
│     ┌────────────────────────────────────────────────┐     │
│     │ Query Vector: [0.234, -0.456, ..., 0.123]      │     │
│     │                                                │     │
│     │ Compare with all 8 entity name vectors         │     │
│     │                                                │     │
│     │ ent-uuid-001 "GreenLife Mart": Score 0.95 ✅  │     │
│     │ ent-uuid-002 "Sống xanh...": Score 0.42       │     │
│     │ ent-uuid-003 "Thân thiện...": Score 0.38      │     │
│     │ ent-uuid-004 "Hà Nội": Score 0.72 ✅          │     │
│     │ ent-uuid-005 "Đà Nẵng": Score 0.71 ✅         │     │
│     │ ent-uuid-006 "TP.HCM": Score 0.73 ✅          │     │
│     │ ent-uuid-007 "120": Score 0.15                │     │
│     │ ent-uuid-008 "2016": Score 0.12               │     │
│     │                                                │     │
│     │ Result: [ent-001(0.95), ent-006(0.73),       │     │
│     │          ent-005(0.71), ent-004(0.72)]       │     │
│     └────────────────────────────────────────────────┘     │
│                                                             │
│  3. Search: Entity_description                              │
│     ┌────────────────────────────────────────────────┐     │
│     │ Similar process, find semantic matches         │     │
│     │                                                │     │
│     │ Result: [ent-001_desc(0.88), ent-004_desc,   │     │
│     │          ent-005_desc, ent-006_desc]         │     │
│     └────────────────────────────────────────────────┘     │
│                                                             │
│  ⏱️  All 3 searches happen IN PARALLEL (async)              │
│      Time: ~100-200ms for all searches combined             │
│                                                             │
│  VECTOR RESULT SET:                                         │
│  {                                                          │
│    "chunks": [chunk-001, chunk-002],                        │
│    "entities": [ent-001, ent-004, ent-005, ent-006]        │
│  }                                                          │
└─────────────────────────────────────────────────────────────┘
                    ⬇️ (parallel with below)
┌─────────────────────────────────────────────────────────────┐
│                  GRAPH STORE SEARCH                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  CYPHER QUERY 1: Find entity by name similarity             │
│  ┌────────────────────────────────────────────────┐        │
│  │ MATCH (e:Entity)                               │        │
│  │ WHERE e.name CONTAINS "GreenLife"              │        │
│  │       OR e.name CONTAINS "Mart"                │        │
│  │ RETURN e                                        │        │
│  │                                                │        │
│  │ Result: ent-uuid-001 ✅                         │        │
│  └────────────────────────────────────────────────┘        │
│                                                             │
│  CYPHER QUERY 2: Find related entities (1-hop)             │
│  ┌────────────────────────────────────────────────┐        │
│  │ MATCH (a:Entity)-[r]->(b:Entity)               │        │
│  │ WHERE a.id = 'ent-uuid-001'                    │        │
│  │ RETURN a, r, b                                 │        │
│  │                                                │        │
│  │ Results:                                       │        │
│  │ - ent-001 --[has_branch_in]--> ent-004 (HN)   │        │
│  │ - ent-001 --[has_branch_in]--> ent-005 (DN)   │        │
│  │ - ent-001 --[has_branch_in]--> ent-006 (HCM)  │        │
│  │ - ent-001 --[founded_in]--> ent-008 (2016)    │        │
│  │ - ent-001 --[follows_directive]--> ent-002    │        │
│  └────────────────────────────────────────────────┘        │
│                                                             │
│  CYPHER QUERY 3: Find location entities (keyword)           │
│  ┌────────────────────────────────────────────────┐        │
│  │ MATCH (e:Entity)                               │        │
│  │ WHERE e.type = "Location"                      │        │
│  │       AND (e.name CONTAINS "đâu"               │        │
│  │            OR e.name CONTAINS "nơi"            │        │
│  │            OR e.name CONTAINS "Hà"             │        │
│  │            OR e.name CONTAINS "Đà"             │        │
│  │            OR e.name CONTAINS "HCM")           │        │
│  │ RETURN e                                        │        │
│  │                                                │        │
│  │ Result: ent-004, ent-005, ent-006 ✅           │        │
│  └────────────────────────────────────────────────┘        │
│                                                             │
│  GRAPH RESULT SET:                                          │
│  {                                                          │
│    "direct_entities": [ent-001],                            │
│    "related_entities": [ent-004, ent-005, ent-006, ent-002],
│    "relationships": [                                       │
│      {source: 001, rel: "has_branch_in", target: 004},      │
│      {source: 001, rel: "has_branch_in", target: 005},      │
│      {source: 001, rel: "has_branch_in", target: 006}       │
│    ]                                                        │
│  }                                                          │
└─────────────────────────────────────────────────────────────┘
                    ⬇️ (parallel with above)
┌─────────────────────────────────────────────────────────────┐
│              RELATIONAL STORE LOOKUP                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Based on entity IDs from Vector & Graph searches:          │
│                                                             │
│  QUERY 1: Entity details                                    │
│  ┌────────────────────────────────────────────────┐        │
│  │ SELECT * FROM entities                         │        │
│  │ WHERE id IN ('ent-001', 'ent-004',            │        │
│  │             'ent-005', 'ent-006')              │        │
│  │                                                │        │
│  │ Result:                                        │        │
│  │ {                                              │        │
│  │   ent-001: {name, type, description, confidence}
│  │   ent-004: {name: "Hà Nội", type: "Location"}  │        │
│  │   ent-005: {name: "Đà Nẵng", type: "Location"} │        │
│  │   ent-006: {name: "TP.HCM", type: "Location"}  │        │
│  │ }                                              │        │
│  └────────────────────────────────────────────────┘        │
│                                                             │
│  QUERY 2: Document chunks (for context)                    │
│  ┌────────────────────────────────────────────────┐        │
│  │ SELECT * FROM document_chunks                  │        │
│  │ WHERE id IN ('chunk-001', 'chunk-002')         │        │
│  │                                                │        │
│  │ Result: Full chunk texts with positions        │        │
│  └────────────────────────────────────────────────┘        │
│                                                             │
│  RELATIONAL RESULT SET:                                     │
│  {                                                          │
│    "entities": {detailed metadata},                         │
│    "chunks": {full texts}                                   │
│  }                                                          │
└─────────────────────────────────────────────────────────────┘
```

### PHASE 3: Result Deduplication & Merging

```
┌─────────────────────────────────────────────────────────────┐
│  RESULTS FROM 3 STORES:                                     │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  FROM VECTOR:                                               │
│  ├─ chunk-001 (0.87)                                        │
│  ├─ chunk-002 (0.65)                                        │
│  ├─ ent-001 (0.95)                                          │
│  ├─ ent-004 (0.72)                                          │
│  ├─ ent-005 (0.71)                                          │
│  └─ ent-006 (0.73)                                          │
│                                                             │
│  FROM GRAPH:                                                │
│  ├─ ent-001 (direct match)  ← DUPLICATE!                   │
│  ├─ ent-004 (related)        ← DUPLICATE!                   │
│  ├─ ent-005 (related)        ← DUPLICATE!                   │
│  ├─ ent-006 (related)        ← DUPLICATE!                   │
│  ├─ ent-002 (relationship target)                           │
│  └─ ent-008 (relationship target)                           │
│                                                             │
│  FROM RELATIONAL:                                           │
│  ├─ Entity metadata (ent-001, ent-004, ent-005, ent-006)   │
│  └─ Chunk content (chunk-001, chunk-002)                   │
│                                                             │
│  ⬇️ DEDUPLICATION                                           │
│                                                             │
│  MERGED SET (unique IDs):                                   │
│  ├─ chunk-001                                               │
│  ├─ chunk-002                                               │
│  ├─ ent-001 ✅ (found in Vector + Graph)                   │
│  ├─ ent-002 ✅ (new from Graph)                            │
│  ├─ ent-004 ✅ (found in Vector + Graph)                   │
│  ├─ ent-005 ✅ (found in Vector + Graph)                   │
│  ├─ ent-006 ✅ (found in Vector + Graph)                   │
│  └─ ent-008 ✅ (new from Graph)                            │
│                                                             │
│  TOTAL UNIQUE RESULTS: 8 items                              │
└─────────────────────────────────────────────────────────────┘
```

### PHASE 4: Ranking & Final Results

```
┌─────────────────────────────────────────────────────────────┐
│  RANKING ALGORITHM:                                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Score each result:                                         │
│                                                             │
│  ent-001 "GreenLife Mart":                                  │
│  ├─ Vector score (Entity_name): 0.95  [weight: 0.5]       │
│  ├─ Vector score (Entity_desc): 0.88  [weight: 0.3]       │
│  ├─ Graph match (direct entity): 1.0  [weight: 0.2]       │
│  ├─ Combined: 0.95*0.5 + 0.88*0.3 + 1.0*0.2 = 0.929      │
│  └─ RANK 1 ⭐ (Highest score)                              │
│                                                             │
│  ent-006 "TP.HCM":                                          │
│  ├─ Vector score (Entity_name): 0.73                        │
│  ├─ Vector score (Entity_desc): 0.71                        │
│  ├─ Graph match (related entity): 0.8 [strong connection]  │
│  ├─ Combined: 0.73*0.5 + 0.71*0.3 + 0.8*0.2 = 0.742      │
│  └─ RANK 2                                                  │
│                                                             │
│  ent-005 "Đà Nẵng":                                         │
│  ├─ Combined: 0.71*0.5 + 0.70*0.3 + 0.8*0.2 = 0.729      │
│  └─ RANK 3                                                  │
│                                                             │
│  ent-004 "Hà Nội":                                          │
│  ├─ Combined: 0.72*0.5 + 0.69*0.3 + 0.8*0.2 = 0.727      │
│  └─ RANK 4                                                  │
│                                                             │
│  chunk-001 (text chunk):                                    │
│  ├─ Vector score: 0.87  [weight: 1.0]                      │
│  ├─ Contains mentioned entities: +0.05 boost               │
│  ├─ Combined: 0.92                                          │
│  └─ RANK 5                                                  │
│                                                             │
│  ent-002 "Sống xanh...":                                    │
│  ├─ Vector score: 0.42 [weight: 0.5]                       │
│  ├─ Graph match (relationship): 0.5 [weight: 0.2]          │
│  ├─ Combined: 0.42*0.5 + 0.5*0.2 = 0.31                  │
│  └─ RANK 6                                                  │
│                                                             │
│  (Other entities with lower scores...)                      │
│                                                             │
│  ⬇️ SORT BY SCORE (descending)                             │
└─────────────────────────────────────────────────────────────┘
```

### PHASE 5: Format & Return

```
┌─────────────────────────────────────────────────────────────┐
│  FINAL RESULT (limit=10):                                   │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  [                                                          │
│    {                                                        │
│      "id": "ent-001",                                       │
│      "type": "Entity",                                      │
│      "name": "GreenLife Mart",                              │
│      "description": "Chuỗi cửa hàng tiện lợi...",          │
│      "entity_type": "Organization",                         │
│      "score": 0.929,                                        │
│      "source": "vector+graph",                              │
│      "related_entities": [                                  │
│        {id: "ent-004", name: "Hà Nội", rel: "has_branch"}  │
│        {id: "ent-005", name: "Đà Nẵng", rel: "has_branch"} │
│        {id: "ent-006", name: "TP.HCM", rel: "has_branch"}   │
│      ]                                                      │
│    },                                                       │
│    {                                                        │
│      "id": "ent-006",                                       │
│      "type": "Entity",                                      │
│      "name": "TP.HCM",                                      │
│      "entity_type": "Location",                             │
│      "score": 0.742,                                        │
│      "source": "vector+graph",                              │
│      "relationship": "has_branch_in (GreenLife Mart)"       │
│    },                                                       │
│    {                                                        │
│      "id": "ent-005",                                       │
│      "type": "Entity",                                      │
│      "name": "Đà Nẵng",                                     │
│      "entity_type": "Location",                             │
│      "score": 0.729,                                        │
│      "source": "vector+graph",                              │
│      "relationship": "has_branch_in (GreenLife Mart)"       │
│    },                                                       │
│    {                                                        │
│      "id": "ent-004",                                       │
│      "type": "Entity",                                      │
│      "name": "Hà Nội",                                      │
│      "entity_type": "Location",                             │
│      "score": 0.727,                                        │
│      "source": "vector+graph",                              │
│      "relationship": "has_branch_in (GreenLife Mart)"       │
│    },                                                       │
│    {                                                        │
│      "id": "chunk-001",                                     │
│      "type": "DocumentChunk",                               │
│      "text": "GreenLife Mart là chuỗi... TP.HCM",           │
│      "score": 0.92,                                         │
│      "source": "vector",                                    │
│      "document_id": "doc-001"                               │
│    }                                                        │
│  ]                                                          │
│                                                             │
│  ✅ RETURNED TO USER (sorted by relevance score)            │
└─────────────────────────────────────────────────────────────┘
```

---

## 📈 Search Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     USER QUERY INPUT                        │
│            "GreenLife Mart ở đâu?"                           │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
        ┌──────────────────────────────────┐
        │  QUERY PREPROCESSING              │
        ├──────────────────────────────────┤
        │ • Generate embedding              │
        │ • Analyze intent                  │
        └──────────────────────────────────┘
                          ⬇️
        ┌──────────────────────────────────┐
        │  MULTI-STORE PARALLEL SEARCH      │
        ├──────────────────────────────────┤
        │                                  │
        │  ┌─ VECTOR: 3 collections       │
        │  │  (ANN similarity search)       │
        │  │                               │
        │  ├─ GRAPH: 3 Cypher queries     │
        │  │  (pattern + traversal)        │
        │  │                               │
        │  └─ RELATIONAL: SQL lookups      │
        │     (metadata + joins)           │
        │                                  │
        └──────────────────────────────────┘
                          ⬇️
        ┌──────────────────────────────────┐
        │  MERGE RESULTS FROM 3 STORES      │
        ├──────────────────────────────────┤
        │ • Deduplicate by ID              │
        │ • Combine scores                 │
        │ • Add relationships              │
        └──────────────────────────────────┘
                          ⬇️
        ┌──────────────────────────────────┐
        │  RANKING & SCORING                │
        ├──────────────────────────────────┤
        │ • Weighted scoring (V+G+R)       │
        │ • Sort by relevance              │
        │ • Apply limit (top-k)            │
        └──────────────────────────────────┘
                          ⬇️
        ┌──────────────────────────────────┐
        │  FORMAT & RETURN                  │
        ├──────────────────────────────────┤
        │ • Structured response             │
        │ • Include metadata                │
        │ • Add relationships               │
        └──────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│              RESULTS TO USER (Top-K)                        │
│  [Entity1(0.929), Entity2(0.742), Chunk1(0.92), ...]       │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Key Search Characteristics

```
┌────────────────────────────────────────────────────────────┐
│  COGNEE SEARCH ADVANTAGES                                  │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  ✅ HYBRID SEARCH:                                         │
│     Not just vector similarity (like ChatGPT RAG)          │
│     Also: Graph relationships + Relational metadata        │
│     → Better understanding of context                      │
│                                                            │
│  ✅ SEMANTIC + STRUCTURED:                                 │
│     Vector: What does the user mean? (similarity)          │
│     Graph: How are things connected? (relationships)       │
│     Relational: What's the exact data? (facts)             │
│                                                            │
│  ✅ PARALLEL EXECUTION:                                    │
│     All 3 stores queried simultaneously                    │
│     Results merged = faster response                       │
│                                                            │
│  ✅ INTELLIGENT DEDUPLICATION:                             │
│     Same entity found in Vector + Graph?                   │
│     Scores combined, not lost                              │
│                                                            │
│  ✅ RELATIONSHIP-AWARE:                                    │
│     Returns not just matches, but context                  │
│     "Entity A is related to B via X relationship"          │
│                                                            │
│  ✅ MULTI-TYPE RESULTS:                                    │
│     Entities + Chunks + Relationships all returned         │
│     User gets complete picture                             │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 🔍 Comparison with Other Search Systems

```
┌──────────────────┬──────────────┬──────────────┬────────────┐
│ Search Type      │ Vector Only  │ Graph Only   │ Cognee     │
├──────────────────┼──────────────┼──────────────┼────────────┤
│ "GreenLife      │              │              │            │
│  ở đâu?"         │              │              │            │
├──────────────────┼──────────────┼──────────────┼────────────┤
│ Step 1: Find     │ Vector       │ Graph        │ All 3      │
│ relevant data    │ similarity   │ traversal    │ parallel   │
│                  │              │              │            │
│ Result:          │ Chunks 0.87  │ Entities     │ Entities   │
│                  │              │ via edges    │ + chunks   │
│                  │              │              │ + metadata │
├──────────────────┼──────────────┼──────────────┼────────────┤
│ Step 2: Get      │ Not done     │ Entities +   │ Entities   │
│ metadata         │              │ some props   │ + chunks   │
│                  │              │ (limited)    │ (complete) │
├──────────────────┼──────────────┼──────────────┼────────────┤
│ Step 3: Show     │ Just chunks  │ Just graph   │ Entities   │
│ relationships    │ (no context) │ edges        │ with       │
│                  │              │ (structural) │ relations  │
│                  │              │              │ (semantic) │
├──────────────────┼──────────────┼──────────────┼────────────┤
│ Relevance        │ Medium       │ High (if     │ Very High  │
│                  │ (semantic    │ graph        │ (combines  │
│                  │  only)       │ complete)    │ all 3)     │
│                  │              │              │            │
│ Speed            │ Fast         │ Medium       │ Fast       │
│                  │ (simple ANN) │ (graph       │ (parallel) │
│                  │              │ traversal)   │            │
│                  │              │              │            │
│ Accuracy         │ Medium       │ High (but    │ Very High  │
│                  │              │ limited to   │ (complete  │
│                  │              │ existing     │ view)      │
│                  │              │ relationships│            │
│                  │              │ )            │            │
└──────────────────┴──────────────┴──────────────┴────────────┘
```

---

## 📌 Part 2: Why ALL Vectors Must Be Embedded?

### Core Question: "Tại sao phải embedding tất cả rows?"

---

## 🧠 Reason 1: Vector Search Requires Vectors

### The Fundamental Problem

```
┌─────────────────────────────────────────────────────────────┐
│  VECTOR DATABASE BASIC OPERATION                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  To do vector search:                                       │
│                                                             │
│  Input: Query text = "GreenLife Mart ở đâu?"               │
│         Query vector = [0.234, -0.456, ..., 0.123]         │
│                                                             │
│  Process: Compare query_vector with ALL vectors in table   │
│           Calculate: Cosine similarity                      │
│                                                             │
│  Formula:                                                   │
│           similarity = query_vector · vector_i              │
│                        ──────────────────────────           │
│                        ||query|| × ||vector_i||             │
│                                                             │
│  To calculate similarity, you NEED vector_i                 │
│  ⬇️ Therefore, EVERY row MUST have a vector                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### Example: What If NOT All Embedded?

```
┌──────────────────────────────────────┐
│  Entity_name Collection (WRONG):     │
├──────────────────────────────────────┤
│                                      │
│  Row 1:                              │
│  id: ent-001                         │
│  name: "GreenLife Mart"              │
│  vector: [0.234, -0.456, ..., 0.789] ✅ HAS VECTOR
│  metadata: {...}                     │
│                                      │
│  Row 2:                              │
│  id: ent-002                         │
│  name: "Sống xanh - Mua sắm xanh"    │
│  vector: NULL or MISSING ❌          │
│  metadata: {...}                     │
│                                      │
│  Row 3:                              │
│  id: ent-003                         │
│  name: "Thân thiện môi trường"       │
│  vector: [0.145, -0.234, ..., 0.567] ✅ HAS VECTOR
│  metadata: {...}                     │
│                                      │
└──────────────────────────────────────┘
                  ⬇️
        Problem During Search:

Query: "Sống xanh" → vector: [0.567, ...]

Search for similarity:
├─ Row 1: Similarity = [0.567, ...] · [0.234, ...] = 0.45 ✅
├─ Row 2: Similarity = [0.567, ...] · NULL = ERROR ❌
├─ Row 3: Similarity = [0.567, ...] · [0.145, ...] = 0.32 ✅
└─ Result: CRASH or INCONSISTENT RESULTS

❌ LanceDB cannot search with missing vectors
❌ ANN index cannot include missing vectors
❌ Similarity calculation fails
```

---

## 🔍 Reason 2: Vector Database Engine Requirements

### LanceDB Architecture

```
┌─────────────────────────────────────────────────────────────┐
│  LANCEDB - Vector Database Engine                           │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Internal Structure for Fast Search:                        │
│                                                             │
│  ┌─ IVF Index (Inverted File)                              │
│  │  ├─ Clusters: Divide vector space into buckets          │
│  │  │  (Cluster-1: vectors near [0.2, -0.4, ...])         │
│  │  │  (Cluster-2: vectors near [0.5, 0.1, ...])          │
│  │  │                                                     │
│  │  └─ Each vector MUST belong to 1 cluster               │
│  │     (Can't cluster NULL/missing vectors)                │
│  │                                                         │
│  ├─ Scalar Quantization                                    │
│  │  └─ Compress 768 dims → reduced dims                   │
│  │     (Requires actual vector data to quantize)           │
│  │                                                         │
│  └─ Distance Index                                         │
│     └─ Pre-compute distances between some vectors         │
│        (Can't pre-compute for missing vectors)             │
│                                                             │
│  REQUIREMENT: Every row MUST have complete vector         │
│              (768 dimensions, no NULL)                     │
│                                                             │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  If any vector is missing:                                   │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  ❌ IVF index cannot cluster the row                         │
│  ❌ Scalar quantization fails                                │
│  ❌ Distance index incomplete                                │
│  ❌ Search query returns incomplete results                  │
│  ❌ Vector DB performance degrades                           │
│                                                              │
│  Solution: ALL rows MUST have complete vectors              │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## 📝 Reason 3: Search Completeness

### What Happens With Missing Vectors?

```
┌──────────────────────────────────────────────────────────┐
│  SCENARIO: Only some entities are embedded               │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Database State:                                         │
│  ├─ ent-001: HAS vector ✅                               │
│  ├─ ent-002: NO vector ❌                                │
│  ├─ ent-003: HAS vector ✅                               │
│  ├─ ent-004: NO vector ❌                                │
│  ├─ ent-005: HAS vector ✅                               │
│  ├─ ent-006: HAS vector ✅                               │
│  ├─ ent-007: NO vector ❌                                │
│  └─ ent-008: HAS vector ✅                               │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  User Query: "Sống xanh"                                 │
│  Expected Results: Should find ent-002 ✅               │
│                   (name = "Sống xanh...")               │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  PROBLEM:                                                │
│  • Vector search in LanceDB                              │
│  • Searches only vectorized rows:                        │
│    ent-001, ent-003, ent-005, ent-006, ent-008          │
│  • Cannot search: ent-002, ent-004, ent-007             │
│                                                          │
│  ❌ RESULT: ent-002 is NOT found                         │
│    (exists in DB but invisible to vector search)         │
│                                                          │
│  CONSEQUENCE:                                            │
│  ├─ User misses relevant data                            │
│  ├─ Incomplete search results                            │
│  ├─ False negatives (entity exists but not found)        │
│  └─ User thinks data is missing, but it's just           │
│     not indexed for search                               │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🎯 Reason 4: Semantic Similarity Requires Embeddings

### Core Concept: Vector = Semantic Meaning

```
┌──────────────────────────────────────────────────────────┐
│  TEXT ≠ VECTOR (different representations)                │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  TEXT REPRESENTATION:                                    │
│  "GreenLife Mart"                                        │
│  ├─ Characters: G-r-e-e-n-L-i-f-e...                   │
│  ├─ Words: ["GreenLife", "Mart"]                         │
│  ├─ Has SPELLING meaning                                │
│  └─ Can do exact matching (search = "GreenLife")        │
│                                                          │
│  VECTOR REPRESENTATION:                                  │
│  [0.234, -0.456, 0.123, ..., 0.789] (768 dims)         │
│  ├─ Encodes SEMANTIC meaning                             │
│  ├─ Similar concepts → similar vectors                  │
│  │   "GreenLife Mart" ≈ [0.234, -0.456, ...]           │
│  │   "Eco-friendly Store" ≈ [0.240, -0.460, ...]       │
│  │   (vectors are close in space)                       │
│  ├─ Different concepts → different vectors              │
│  │   "GreenLife Mart" ≈ [0.234, -0.456, ...]           │
│  │   "Bank Account" ≈ [0.012, 0.890, ...]              │
│  │   (vectors are far in space)                         │
│  └─ Can do SEMANTIC similarity (not just exact match)   │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  WHY VECTORS?                                            │
│                                                          │
│  Without vectors (text-only search):                     │
│  ├─ Query: "eco-friendly store"                          │
│  ├─ Search text: "GreenLife Mart"                        │
│  ├─ Result: NO MATCH (different words)                   │
│  └─ Problem: Lost semantic connection                    │
│                                                          │
│  With vectors (semantic search):                         │
│  ├─ Query: "eco-friendly store" → [0.235, -0.455, ...]│
│  ├─ Search: "GreenLife Mart" → [0.234, -0.456, ...]    │
│  ├─ Similarity: 0.98 (vectors are very close!)          │
│  ├─ Result: MATCH FOUND                                  │
│  └─ Benefit: Understands meaning, not just words        │
│                                                          │
│  REQUIREMENT:                                            │
│  To do semantic similarity:                              │
│  ├─ ALL entities need vectors                            │
│  ├─ ALL chunks need vectors                              │
│  └─ So you can compare with query vector                │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🔐 Reason 5: Consistency & Predictability

### Contract of Vector Database

```
┌──────────────────────────────────────────────────────────┐
│  VECTOR DATABASE CONTRACT                                 │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  "Every data in collection is searchable via similarity" │
│                                                          │
│  Implication:                                            │
│  ├─ You add row R to collection C                        │
│  ├─ User searches C                                      │
│  ├─ R should appear in results (if relevant)             │
│  └─ You can DEPEND on R being discoverable               │
│                                                          │
│  To satisfy this contract:                               │
│  ├─ R MUST have a vector                                 │
│  ├─ Vector MUST be indexed                               │
│  ├─ Vector MUST be searchable                            │
│  └─ R MUST be discoverable                               │
│                                                          │
│  PROBLEM if not all embedded:                            │
│  ├─ Some rows are discoverable (have vectors)            │
│  ├─ Some rows are NOT (missing vectors)                  │
│  ├─ Inconsistent behavior                                │
│  ├─ Users never know if data is in DB or just not found  │
│  └─ Breaks trust in system                               │
│                                                          │
│  SOLUTION: Embed EVERY row                               │
│  ├─ All rows equally discoverable                        │
│  ├─ Consistent behavior                                  │
│  ├─ Predictable results                                  │
│  └─ User knows: if not found → truly not in DB          │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 💾 Reason 6: LanceDB Technical Constraint

### Column Definition in LanceDB

```
┌──────────────────────────────────────────────────────────┐
│  TABLE SCHEMA Definition (LanceDB)                        │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  When creating collection:                               │
│                                                          │
│  db.create_table(                                        │
│    "Entity_name",                                        │
│    data=[                                                │
│      {                                                   │
│        "id": "ent-001",                                  │
│        "name": "GreenLife Mart",                         │
│        "vector": [0.234, -0.456, ..., 0.789],           │
│        # ↑ Vector column defined                         │
│        "metadata": {...}                                 │
│      },                                                  │
│      {                                                   │
│        "id": "ent-002",                                  │
│        "name": "Sống xanh...",                           │
│        "vector": [0.567, 0.123, ..., 0.456],            │
│        # ↑ Vector column must exist in ALL rows          │
│        "metadata": {...}                                 │
│      }                                                   │
│    ]                                                     │
│  )                                                       │
│                                                          │
│  LanceDB Rule: Vector column MUST exist in ALL rows     │
│                                                          │
│  If one row has NULL vector:                             │
│  ├─ Table creation fails OR                              │
│  ├─ Search excludes that row OR                          │
│  └─ Index construction incomplete                        │
│                                                          │
│  REQUIREMENT: ALL rows must have vectors                 │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🎲 Reason 7: Practical Embedding Cost-Benefit

### Why Embed Everything (Not Selective)?

```
┌──────────────────────────────────────────────────────────┐
│  OPTION A: Selective Embedding (WRONG)                    │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Idea: Only embed "important" rows                       │
│                                                          │
│  Problems:                                               │
│  ├─ Who decides what's "important"?                      │
│  │   (At ingestion time, you don't know user queries)   │
│  │                                                       │
│  ├─ User: "Find location for GreenLife Mart"             │
│  │   You didn't embed "Đà Nẵng" (thought it's not       │
│  │   important), but it's in relationship!              │
│  │   → Result: NOT FOUND                                 │
│  │                                                       │
│  ├─ Performance: Saving embedding time is small          │
│  │   Cost of missing data: HUGE                          │
│  │   (Users lose trust, queries fail)                    │
│  │                                                       │
│  ├─ Complexity: Need to track which are embedded        │
│  │   (Extra code, extra bugs)                           │
│  │                                                       │
│  └─ Unpredictable: Some entities searchable,             │
│     some not (bad UX)                                    │
│                                                          │
│                                                          │
│  OPTION B: Embed Everything (CORRECT) ✅                 │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Approach: Embed EVERY entity, EVERY chunk              │
│                                                          │
│  Benefits:                                               │
│  ├─ Completeness: All data discoverable                  │
│  │   (User can find anything)                            │
│  │                                                       │
│  ├─ Consistency: Same behavior for all queries           │
│  │   (Predictable results)                               │
│  │                                                       │
│  ├─ Simplicity: No selective logic needed                │
│  │   (Just embed everything)                             │
│  │                                                       │
│  ├─ Flexibility: User queries are unrestricted           │
│  │   (Find any entity or relationship)                   │
│  │                                                       │
│  ├─ Cost: Embedding is cheap (relative to value)         │
│  │   • nomic-embed-text: ~100k tokens/sec               │
│  │   • 1000 entities: ~10ms to embed all                 │
│  │   • Cost: Negligible                                  │
│  │                                                       │
│  └─ Trust: Users know: if not found → truly not in DB   │
│     (Not just "wasn't embedded")                         │
│                                                          │
│  RECOMMENDATION: Always embed everything                 │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 📊 Summary Table

```
┌────────────────────┬──────────────────────┬─────────────────┐
│ WHY EMBED ALL      │ CONSEQUENCE          │ IMPACT          │
│ ROWS?              │ OF NOT EMBEDDING      │                 │
├────────────────────┼──────────────────────┼─────────────────┤
│ 1. Vector search   │ Similarity calc      │ Search fails    │
│    requires        │ impossible           │                 │
│    vectors         │                      │                 │
│                    │                      │                 │
│ 2. LanceDB ANN     │ Index incomplete     │ Performance     │
│    index needs     │ Clustering fails     │ degrades        │
│    all vectors     │                      │                 │
│                    │                      │                 │
│ 3. Complete       │ Some rows            │ Incomplete      │
│    search results  │ invisible to search  │ results         │
│                    │                      │                 │
│ 4. Semantic        │ Can't compare        │ Loses semantic  │
│    similarity      │ with query vector    │ matching        │
│                    │                      │                 │
│ 5. Consistency     │ Unpredictable        │ Loss of trust   │
│                    │ behavior             │ in system       │
│                    │                      │                 │
│ 6. LanceDB         │ Table schema         │ Errors or       │
│    schema column   │ invalid              │ incomplete      │
│                    │                      │                 │
│ 7. Cost-benefit    │ Code complexity      │ More bugs,      │
│    ratio           │ data loss risk       │ worse quality   │
│                    │                      │                 │
└────────────────────┴──────────────────────┴─────────────────┘
```

---

## 🔗 Integration with Search

### How Embedding All Vectors Enables Good Search

```
┌──────────────────────────────────────────────────────────┐
│  GOOD SEARCH PIPELINE (All Vectors):                      │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Data Added:                                             │
│  ├─ ent-001: GreenLife Mart      → [0.234, ...] ✅      │
│  ├─ ent-002: Sống xanh           → [0.567, ...] ✅      │
│  ├─ ent-003: Thân thiện          → [0.123, ...] ✅      │
│  ├─ ent-004: Hà Nội              → [0.456, ...] ✅      │
│  ├─ ent-005: Đà Nẵng             → [0.789, ...] ✅      │
│  └─ ent-006: TP.HCM              → [0.890, ...] ✅      │
│                                                          │
│  Vector Store State: COMPLETE ✅                         │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  User Query: "Sống xanh"                                 │
│  → Query vector: [0.565, 0.120, ...]                    │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  Search Process:                                         │
│  ├─ Compare with all 6 vectors (100% coverage)          │
│  ├─ Find similarity: ent-002 (0.98) ✅ TOP HIT          │
│  ├─ Also find: ent-001 (0.42), ent-004 (0.35)           │
│  └─ Return all relevant results                          │
│                                                          │
│  Result Quality: EXCELLENT ✅                            │
│  └─ Found relevant entity                               │
│  └─ No missing data                                      │
│  └─ Complete results set                                 │
│                                                          │
└──────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────┐
│  BAD SEARCH PIPELINE (Selective Vectors):                 │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Data Added (selective embedding):                       │
│  ├─ ent-001: GreenLife Mart      → [0.234, ...] ✅      │
│  ├─ ent-002: Sống xanh           → NO VECTOR ❌         │
│  │                   (decided not "important")           │
│  ├─ ent-003: Thân thiện          → [0.123, ...] ✅      │
│  ├─ ent-004: Hà Nội              → NO VECTOR ❌         │
│  ├─ ent-005: Đà Nẵng             → [0.789, ...] ✅      │
│  └─ ent-006: TP.HCM              → NO VECTOR ❌         │
│                                                          │
│  Vector Store State: INCOMPLETE ❌                       │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  User Query: "Sống xanh"                                 │
│  → Query vector: [0.565, 0.120, ...]                    │
│                                                          │
│         ⬇️                                               │
│                                                          │
│  Search Process:                                         │
│  ├─ Can only compare with 3 vectors (50% coverage!)      │
│  ├─ ent-002 NOT found (no vector) ❌ MISS!              │
│  ├─ Find: ent-001 (0.42), ent-003 (0.15)                │
│  └─ Return incomplete results                            │
│                                                          │
│  Result Quality: POOR ❌                                  │
│  └─ Missing relevant entity (ent-002)                   │
│  └─ User thinks data is missing                         │
│  └─ Incomplete, unreliable results                      │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🎯 Final Answer

### To user's two questions:

#### 1️⃣ "Cơ chế search của Cognee là gì?"

**Cognee uses HYBRID SEARCH (3-Store):**

1. **Query Preprocessing** → Generate embedding
2. **Parallel Multi-Store Search**:
   - **Vector Store**: ANN similarity in 3 collections
   - **Graph Store**: Cypher queries for relationships
   - **Relational Store**: SQL lookups for metadata
3. **Merge Results** → Deduplicate by ID
4. **Ranking** → Weighted score (Vector + Graph + Relational)
5. **Format & Return** → Top-K results to user

**Advantage**: Not just "semantic similarity" (like RAG), but also understands relationships and structure.

---

#### 2️⃣ "Tại sao phải embedding tất cả rows?"

**7 Technical Reasons:**

1. **Vector search needs vectors** → Can't calculate similarity without embedding
2. **LanceDB ANN index requires all vectors** → Cannot index NULL/missing vectors
3. **Completeness** → All data must be discoverable via search
4. **Semantic similarity** → Vectors encode meaning, text doesn't
5. **Consistency** → All rows equally searchable (no "hidden" data)
6. **Schema requirement** → LanceDB vector column must exist in all rows
7. **Cost-benefit** → Embedding is cheap, missing data is expensive

**Bottom line**: Vector databases fundamentally require embeddings on every row to function. Not embedding all rows breaks the search mechanism and creates unpredictable, incomplete results.
