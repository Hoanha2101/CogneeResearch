# Cognee Memify: Chi Tiết Workflow & Implementation

## 📍 Overview: Memify là gì?

### Official Definition (từ docs.cognee.ai)

```
Memify = "Semantic enrichment of existing knowledge graphs with derived facts"

Không như Add + Cognify (tạo graph từ raw data):
Memify làm việc trên EXISTING graph → Tạo derived facts mới
```

---

## 🎯 Memify Fits Where?

### Data Flow in Cognee

```
┌─────────────────────────────────────────────────────────────┐
│              COGNEE WORKFLOW - 3 OPERATIONS                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  PHASE 1: Add Data                                          │
│  ├─ await cognee.add(text)                                  │
│  ├─ Parse files, chunk text                                 │
│  └─ Store in: SQL (chunks) + Vector (embeddings)           │
│                                                             │
│  PHASE 2: Build Knowledge Graph                             │
│  ├─ await cognee.cognify()                                  │
│  ├─ Extract entities + relationships                        │
│  └─ Store in: Graph (nodes + edges) + Vector               │
│                                                             │
│  ⭐ PHASE 3: Enrich Graph (NEW) ⭐                          │
│  ├─ await cognee.memify()                                   │
│  ├─ Extract derived facts from EXISTING graph              │
│  ├─ Create NEW associations                                 │
│  └─ Add to: Graph (new nodes + edges) + Vector             │
│                                                             │
│  PHASE 4: Search                                            │
│  └─ await cognee.search()  ← Now searches ENRICHED graph   │
│                                                             │
└─────────────────────────────────────────────────────────────┘

Example:
┌─────────────────────────────────────────┐
│ After Cognify:                          │
│ Entities: GreenLife, Mart, Location     │
│ Edges: GreenLife --[has_branch]-> HN    │
│                                         │
│ After Memify (enrichment):              │
│ + New entity: "GreenLife Group"         │
│ + New edge: GreenLife -[subsidiary]->   │
│ + New facts: "Eco-friendly company"     │
└─────────────────────────────────────────┘
```

---

## ⚙️ Memify Workflow - Chi Tiết 4 Bước

### STEP 1: Initialization & User Validation

```
┌─────────────────────────────────────────────────────────────┐
│  User Call: await cognee.memify(dataset="shopping_demo")    │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  COGNEE INTERNAL: Initialize Memify                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  1. Identify Dataset                                        │
│     ├─ dataset = "shopping_demo"                            │
│     └─ Lookup in SQL: datasets table                        │
│        Result: {dataset_id, created_at, chunk_count, ...}   │
│                                                             │
│  2. Check User Permissions                                  │
│     ├─ Who is the current user?                             │
│     ├─ Do they have access to "shopping_demo"?              │
│     └─ Query: SELECT permissions FROM user_access          │
│        WHERE user_id = current_user                         │
│        AND dataset_id = shopping_demo_id                    │
│                                                             │
│  3. Check Existing Knowledge Graph                          │
│     ├─ Graph exists? (Check Kuzu)                          │
│     ├─ Has entities? Has relationships?                     │
│     └─ If NO graph → ERROR: "Run cognify() first"          │
│                                                             │
│  4. Load Pipeline Configuration                             │
│     ├─ Default tasks or custom?                             │
│     ├─ Which extraction tasks to run?                       │
│     ├─ Which enrichment tasks to run?                       │
│     └─ Load from: config or custom parameter                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
        Configuration for memify:
        ├─ incremental_loading: False (⚠️ Important!)
        ├─ use_pipeline_cache: False (⚠️ Important!)
        ├─ extraction_tasks: [...]
        └─ enrichment_tasks: [...]
```

### STEP 2: Extract Data from Existing Graph

```
┌─────────────────────────────────────────────────────────────┐
│  EXTRACT PHASE: Pull data from knowledge graph              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  2.1: Get all nodes from Graph (Kuzu)                       │
│  ┌─────────────────────────────────────────────┐            │
│  │ CYPHER QUERY:                               │            │
│  │ MATCH (n:Entity)                            │            │
│  │ WHERE n.dataset_id = 'shopping_demo'        │            │
│  │ RETURN n.id, n.name, n.type, n.properties   │            │
│  │                                             │            │
│  │ Result: 8 entities                          │            │
│  │ ├─ ent-001: GreenLife Mart (Organization)   │            │
│  │ ├─ ent-002: Sống xanh (Concept)             │            │
│  │ ├─ ent-003: Thân thiện (Attribute)          │            │
│  │ ├─ ent-004: Hà Nội (Location)               │            │
│  │ ├─ ent-005: Đà Nẵng (Location)              │            │
│  │ ├─ ent-006: TP.HCM (Location)               │            │
│  │ ├─ ent-007: 120 (Metric)                    │            │
│  │ └─ ent-008: 2016 (Date)                     │            │
│  └─────────────────────────────────────────────┘            │
│                                                             │
│  2.2: Get all relationships from Graph                      │
│  ┌─────────────────────────────────────────────┐            │
│  │ CYPHER QUERY:                               │            │
│  │ MATCH (a:Entity)-[r]->(b:Entity)            │            │
│  │ WHERE a.dataset_id = 'shopping_demo'        │            │
│  │ RETURN a.id, r.type, b.id, r.properties     │            │
│  │                                             │            │
│  │ Result: 7 relationships                     │            │
│  │ ├─ ent-001 --[follows_directive]--> ent-002 │            │
│  │ ├─ ent-001 --[provides_with_attribute]-...  │            │
│  │ ├─ ent-001 --[has_branch_in]--> ent-004     │            │
│  │ ├─ ent-001 --[has_branch_in]--> ent-005     │            │
│  │ ├─ ent-001 --[has_branch_in]--> ent-006     │            │
│  │ ├─ ent-001 --[has_branch_count]--> ent-007  │            │
│  │ └─ ent-001 --[founded_in]--> ent-008        │            │
│  └─────────────────────────────────────────────┘            │
│                                                             │
│  2.3: Get Document Chunks (for context)                     │
│  ┌─────────────────────────────────────────────┐            │
│  │ SQL QUERY:                                  │            │
│  │ SELECT id, text, position                   │            │
│  │ FROM document_chunks                        │            │
│  │ WHERE dataset_id = 'shopping_demo'          │            │
│  │                                             │            │
│  │ Result: 2 chunks                            │            │
│  │ ├─ chunk-001: "GreenLife Mart là chuỗi..." │            │
│  │ └─ chunk-002: "...Hà Nội, Đà Nẵng, TP.HCM" │            │
│  └─────────────────────────────────────────────┘            │
│                                                             │
│  2.4: Create Triplets for Processing                        │
│  ┌─────────────────────────────────────────────┐            │
│  │ Data Structure: Triplet = (subject, relation, object)   │            │
│  │                                             │            │
│  │ From relationships → Create triplets:       │            │
│  │ ├─ Triplet: GreenLife | follows | Sống xanh │            │
│  │ ├─ Triplet: GreenLife | provides_with | ...│            │
│  │ ├─ Triplet: GreenLife | has_branch | HN    │            │
│  │ ├─ Triplet: GreenLife | has_branch | DN    │            │
│  │ ├─ Triplet: GreenLife | has_branch | HCM   │            │
│  │ ├─ Triplet: GreenLife | has_count | 120    │            │
│  │ └─ Triplet: GreenLife | founded_in | 2016  │            │
│  │                                             │            │
│  │ Each triplet also includes:                 │            │
│  │ └─ related_chunks: [chunk-001, chunk-002]   │            │
│  │    (source documents that support this      │            │
│  │     relationship)                           │            │
│  └─────────────────────────────────────────────┘            │
│                                                             │
│  EXTRACTION RESULT:                                         │
│  ├─ 8 entities (with full properties)                       │
│  ├─ 7 relationships (as triplets)                           │
│  ├─ 2 context chunks                                        │
│  └─ Full graph snapshot ready for enrichment                │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### STEP 3: Apply Enrichment Tasks (DEFAULT)

```
┌─────────────────────────────────────────────────────────────┐
│  ENRICHMENT PHASE: Run LLM tasks to derive new facts        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  DEFAULT TASKS (built-in):                                  │
│                                                             │
│  Task 1: Extract Subgraph Chunks                            │
│  ┌──────────────────────────────────────────┐              │
│  │ Purpose: Identify relevant portions      │              │
│  │ Input: All 7 triplets + 2 chunks         │              │
│  │                                          │              │
│  │ LLM Instruction:                         │              │
│  │ "Given these facts about GreenLife:      │              │
│  │  - It's a eco-friendly store             │              │
│  │  - Has branches in HN, DN, HCM           │              │
│  │  - Founded in 2016                       │              │
│  │  - Has 120+ stores                       │              │
│  │                                          │              │
│  │  What are the meaningful subgraph        │              │
│  │  patterns to extract?"                   │              │
│  │                                          │              │
│  │ LLM Output:                              │              │
│  │ "Key subgraphs:                          │              │
│  │  1. Location network:                    │              │
│  │     GreenLife → has_branch → [HN, DN,HCM]
│  │                                          │              │
│  │  2. Identity:                            │              │
│  │     GreenLife | follows | Sống xanh      │              │
│  │                                          │              │
│  │  3. Scale:                               │              │
│  │     GreenLife | has_count | 120"         │              │
│  └──────────────────────────────────────────┘              │
│                                                             │
│  Task 2: Add Rule Associations                              │
│  ┌──────────────────────────────────────────┐              │
│  │ Purpose: Create coding rules + derived    │              │
│  │          facts from existing context      │              │
│  │                                          │              │
│  │ Input: Extracted subgraphs + chunks       │              │
│  │                                          │              │
│  │ LLM Instruction:                         │              │
│  │ "Based on the location network pattern:  │              │
│  │  GreenLife → has_branch → [HN,DN,HCM]    │              │
│  │                                          │              │
│  │  Create DERIVED FACTS:                   │              │
│  │  1. What can you infer?                  │              │
│  │  2. What rules apply?                    │              │
│  │  3. What new associations to add?"       │              │
│  │                                          │              │
│  │ LLM Output:                              │              │
│  │ DERIVED FACTS:                           │              │
│  │                                          │              │
│  │ 1. New Entity: "GreenLife Vietnam"       │              │
│  │    Type: Organization                    │              │
│  │    Description: "Parent organization of  │              │
│  │                  all GreenLife branches" │              │
│  │                                          │              │
│  │ 2. New Entity: "Southern Vietnam"        │              │
│  │    Type: Region                          │              │
│  │    Description: "Area covering HCM, DN"  │              │
│  │                                          │              │
│  │ 3. New Relationship:                     │              │
│  │    GreenLife --[operates_in]->           │              │
│  │    Southern Vietnam                      │              │
│  │                                          │              │
│  │ 4. Coding Rule:                          │              │
│  │    IF Entity.type = Organization         │              │
│  │    AND has_multiple_branches              │              │
│  │    THEN add [parent_organization]         │              │
│  │    edge to new meta-entity                │              │
│  │                                          │              │
│  │ 5. Derived Metric:                       │              │
│  │    Store Count: 120                      │              │
│  │    Coverage: "Nationwide" (inferred       │              │
│  │    from having 3+ major cities)          │              │
│  └──────────────────────────────────────────┘              │
│                                                             │
│  Task 3-N: Custom Enrichment Tasks                          │
│  ┌──────────────────────────────────────────┐              │
│  │ If user provides custom tasks:           │              │
│  │ await cognee.memify(                      │              │
│  │     enrichment_tasks=[                    │              │
│  │       CustomTask1(),                      │              │
│  │       CustomTask2()                       │              │
│  │     ]                                     │              │
│  │ )                                         │              │
│  │                                          │              │
│  │ Each task:                                │              │
│  │ - Input: Triplets + chunks                │              │
│  │ - Process: LLM extraction                 │              │
│  │ - Output: New nodes/edges                 │              │
│  └──────────────────────────────────────────┘              │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

### STEP 4: Store Derived Facts (Back to 3 Stores)

```
┌─────────────────────────────────────────────────────────────┐
│  STORAGE PHASE: Save new nodes + edges + embeddings        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  4.1: New Entities Generated by Tasks                       │
│  ┌─────────────────────────────────────────┐               │
│  │ From enrichment tasks:                  │               │
│  │                                         │               │
│  │ NEW Entity 1: "GreenLife Vietnam"       │               │
│  │ ├─ id: ent-uuid-009 (NEW)               │               │
│  │ ├─ name: "GreenLife Vietnam"            │               │
│  │ ├─ type: "Organization"                 │               │
│  │ ├─ description: "Parent organization"   │               │
│  │ ├─ source: "derived_from_memify"        │               │
│  │ ├─ confidence: 0.92                     │               │
│  │ └─ created_by_task: "Add Rule Assoc"    │               │
│  │                                         │               │
│  │ NEW Entity 2: "Southern Vietnam"        │               │
│  │ ├─ id: ent-uuid-010 (NEW)               │               │
│  │ ├─ name: "Southern Vietnam"             │               │
│  │ ├─ type: "Region"                       │               │
│  │ ├─ description: "Area covering HCM, DN"│               │
│  │ ├─ source: "derived_from_memify"        │               │
│  │ └─ created_by_task: "Add Rule Assoc"    │               │
│  └─────────────────────────────────────────┘               │
│                 ⬇️ SAVE TO RELATIONAL (SQL)                 │
│                                                             │
│  INSERT INTO entities:                                      │
│  ├─ ent-uuid-009: GreenLife Vietnam, ...                   │
│  └─ ent-uuid-010: Southern Vietnam, ...                    │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  4.2: New Relationships from Tasks                          │
│  ┌─────────────────────────────────────────┐               │
│  │ NEW Relationship 1:                     │               │
│  │ ├─ id: rel-uuid-008 (NEW)               │               │
│  │ ├─ source_id: ent-001 (GreenLife)       │               │
│  │ ├─ target_id: ent-010 (Southern VN)     │               │
│  │ ├─ relation_type: "operates_in"         │               │
│  │ ├─ source_triplet: [ent-001, has_branch,│               │
│  │ │                  [ent-005, ent-006]]   │               │
│  │ ├─ confidence: 0.89                     │               │
│  │ └─ created_by_task: "Add Rule Assoc"    │               │
│  │                                         │               │
│  │ NEW Relationship 2:                     │               │
│  │ ├─ id: rel-uuid-009 (NEW)               │               │
│  │ ├─ source_id: ent-001 (GreenLife)       │               │
│  │ ├─ target_id: ent-009 (GreenLife VN)    │               │
│  │ ├─ relation_type: "headquarters"        │               │
│  │ ├─ confidence: 0.91                     │               │
│  │ └─ created_by_task: "Add Rule Assoc"    │               │
│  └─────────────────────────────────────────┘               │
│                 ⬇️ SAVE TO RELATIONAL (SQL)                 │
│                                                             │
│  INSERT INTO relationships:                                 │
│  ├─ rel-uuid-008: GreenLife → operates_in → Southern VN    │
│  └─ rel-uuid-009: GreenLife → headquarters → GreenLife VN  │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  4.3: Add to Graph (Kuzu)                                  │
│  ┌─────────────────────────────────────────┐               │
│  │ CYPHER QUERIES:                         │               │
│  │                                         │               │
│  │ CREATE (:Entity {                       │               │
│  │   id: 'ent-uuid-009',                   │               │
│  │   name: 'GreenLife Vietnam',            │               │
│  │   type: 'Organization',                 │               │
│  │   confidence: 0.92,                     │               │
│  │   source: 'derived_from_memify'         │               │
│  │ })                                      │               │
│  │                                         │               │
│  │ CREATE (:Entity {                       │               │
│  │   id: 'ent-uuid-010',                   │               │
│  │   name: 'Southern Vietnam',             │               │
│  │   type: 'Region'                        │               │
│  │ })                                      │               │
│  │                                         │               │
│  │ CREATE (ent-001)-[:operates_in]->       │               │
│  │         (ent-010)                       │               │
│  │                                         │               │
│  │ CREATE (ent-001)-[:headquarters]->      │               │
│  │         (ent-009)                       │               │
│  └─────────────────────────────────────────┘               │
│                 ⬇️ SAVE TO GRAPH (Kuzu)                     │
│                                                             │
│  ✅ 2 new nodes added                                       │
│  ✅ 2 new edges added                                       │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  4.4: Generate Embeddings for New Data                      │
│  ┌─────────────────────────────────────────┐               │
│  │ For each new entity + relationship:      │               │
│  │                                         │               │
│  │ NEW Entity "GreenLife Vietnam":         │               │
│  │ └─ Embed: "GreenLife Vietnam" →         │               │
│  │   [0.456, -0.234, ..., 0.789] (NEW)    │               │
│  │   (768 dimensions)                      │               │
│  │                                         │               │
│  │ NEW Entity "Southern Vietnam":          │               │
│  │ └─ Embed: "Southern Vietnam" →          │               │
│  │   [0.567, 0.123, ..., 0.456] (NEW)     │               │
│  │   (768 dimensions)                      │               │
│  │                                         │               │
│  │ NEW Relationship description:           │               │
│  │ └─ Embed: "GreenLife operates in...     │               │
│  │   Southern Vietnam" →                   │               │
│  │   [0.234, -0.567, ..., 0.890] (NEW)    │               │
│  └─────────────────────────────────────────┘               │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  4.5: Add to Vector Store (LanceDB)                        │
│  ┌─────────────────────────────────────────┐               │
│  │ UPDATE Collections:                     │               │
│  │                                         │               │
│  │ Collection: Entity_name                 │               │
│  │ ADD Row:                                │               │
│  │ {                                       │               │
│  │   id: "ent-uuid-009",                   │               │
│  │   name: "GreenLife Vietnam",            │               │
│  │   vector: [0.456, -0.234, ..., 0.789], │               │
│  │   metadata: {                           │               │
│  │     entity_id: "ent-uuid-009",          │               │
│  │     created_by: "memify",               │               │
│  │     task: "Add Rule Associations",      │               │
│  │     confidence: 0.92                    │               │
│  │   }                                     │               │
│  │ }                                       │               │
│  │                                         │               │
│  │ Collection: Entity_description          │               │
│  │ ADD Row:                                │               │
│  │ {                                       │               │
│  │   id: "ent-uuid-009_desc",              │               │
│  │   description: "Parent organization...",│               │
│  │   vector: [0.345, 0.234, ..., 0.567],  │               │
│  │   metadata: {...}                       │               │
│  │ }                                       │               │
│  │                                         │               │
│  │ (Similar for ent-uuid-010)              │               │
│  └─────────────────────────────────────────┘               │
│                 ⬇️ SAVE TO VECTOR (LanceDB)                 │
│                                                             │
│  ✅ 4 new vector rows added (2 entities × 2 fields)        │
│                                                             │
│  ─────────────────────────────────────────────────────────  │
│                                                             │
│  MEMIFY STORAGE COMPLETE:                                  │
│  ├─ SQL: +2 entities, +2 relationships                     │
│  ├─ Graph: +2 nodes, +2 edges                              │
│  └─ Vector: +4 embeddings                                  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔍 Complete Memify Pipeline Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                 USER CALLS MEMIFY                            │
│         await cognee.memify(dataset="shopping_demo")         │
└──────────────────────────────────────────────────────────────┘
                          ⬇️
┌──────────────────────────────────────────────────────────────┐
│  STEP 1: INITIALIZATION                                      │
├──────────────────────────────────────────────────────────────┤
│  ✓ Identify dataset                                          │
│  ✓ Check user permissions                                    │
│  ✓ Verify existing knowledge graph (Kuzu)                   │
│  ✓ Load task configuration                                   │
└──────────────────────────────────────────────────────────────┘
                          ⬇️
┌──────────────────────────────────────────────────────────────┐
│  STEP 2: EXTRACTION (Pull from Graph)                        │
├──────────────────────────────────────────────────────────────┤
│  ✓ Query all entities from Kuzu                             │
│  ✓ Query all relationships from Kuzu                        │
│  ✓ Fetch document chunks from SQL                           │
│  ✓ Create Triplet objects (subject, relation, object)       │
│  ✓ Attach context (source chunks)                           │
│                                                              │
│  Result: {                                                  │
│    entities: [8 entities],                                  │
│    triplets: [7 triplets with context],                     │
│    chunks: [2 source documents]                             │
│  }                                                          │
└──────────────────────────────────────────────────────────────┘
                          ⬇️
┌──────────────────────────────────────────────────────────────┐
│  STEP 3: ENRICHMENT (Apply LLM Tasks)                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  For each enrichment task:                                   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ Task Input: Triplets + Context                      │   │
│  │     GreenLife | has_branch | [HN, DN, HCM]          │   │
│  │     GreenLife | founded_in | 2016                   │   │
│  │     GreenLife | has_count | 120                     │   │
│  │                                                      │   │
│  │ LLM Processing:                                      │   │
│  │ "What can be derived from these facts?"              │   │
│  │                                                      │   │
│  │ Output: New Facts                                    │   │
│  │  - New entity: "GreenLife Vietnam"                   │   │
│  │  - New entity: "Southern Vietnam Region"            │   │
│  │  - New relationship: operates_in                     │   │
│  │  - Coding rule: multi-branch parent org              │   │
│  │  - Derived metric: nationwide coverage              │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                              │
│  Default Tasks:                                              │
│  1. Extract Subgraph Chunks                                  │
│  2. Add Rule Associations                                    │
│                                                              │
│  Custom Tasks: User-provided                                 │
│                                                              │
│  ⚠️ IMPORTANT: incremental_loading = False                   │
│     → ALL entities re-processed (not cached)                │
│     → Ensures consistent enrichment                         │
└──────────────────────────────────────────────────────────────┘
                          ⬇️
┌──────────────────────────────────────────────────────────────┐
│  STEP 4: STORAGE (Save Derived Facts)                        │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  For each derived fact:                                      │
│                                                              │
│  ├─ SQL INSERT (entities table)                              │
│  │  └─ ent-uuid-009: GreenLife Vietnam                       │
│  │  └─ ent-uuid-010: Southern Vietnam                        │
│  │                                                          │
│  ├─ SQL INSERT (relationships table)                         │
│  │  └─ rel-uuid-008: GreenLife operates_in Southern VN      │
│  │  └─ rel-uuid-009: GreenLife headquarters GreenLife VN    │
│  │                                                          │
│  ├─ KUZU CREATE nodes                                        │
│  │  └─ (:Entity {id: ent-uuid-009, ...})                     │
│  │  └─ (:Entity {id: ent-uuid-010, ...})                     │
│  │                                                          │
│  ├─ KUZU CREATE edges                                        │
│  │  └─ (ent-001)-[:operates_in]->(ent-010)                   │
│  │  └─ (ent-001)-[:headquarters]->(ent-009)                  │
│  │                                                          │
│  ├─ EMBEDDING generation (for new entities)                  │
│  │  └─ "GreenLife Vietnam" → [0.456, ...] (768-dim)         │
│  │  └─ "Southern Vietnam" → [0.567, ...] (768-dim)          │
│  │                                                          │
│  └─ LANCEDB INSERT (Entity_name, Entity_description)        │
│     └─ 4 new vector rows                                    │
│                                                              │
└──────────────────────────────────────────────────────────────┘
                          ⬇️
┌──────────────────────────────────────────────────────────────┐
│  RESULT: Enriched Knowledge Graph                            │
├──────────────────────────────────────────────────────────────┤
│  ✅ BEFORE Memify:                                           │
│     Entities: 8                                              │
│     Relationships: 7                                         │
│     Derived facts: 0                                         │
│                                                              │
│  ✅ AFTER Memify:                                            │
│     Entities: 10 (+2 new)                                    │
│     Relationships: 9 (+2 new)                                │
│     Derived facts: 3 (coding rules, metrics, etc.)          │
│     Vector rows: +4 new embeddings                           │
│                                                              │
│  ✅ NEW Search Capabilities:                                 │
│     - Find "GreenLife Vietnam" (new entity)                  │
│     - Find organization hierarchies                         │
│     - Search by region/coverage area                         │
│     - Use SearchType.CODING_RULES                            │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

---

## ⚙️ Key Configuration: Incremental vs Full

### Why incremental_loading = False in Memify?

```
┌────────────────────────────────────────────────────────────┐
│  INCREMENTAL PROCESSING COMPARISON                         │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  COGNIFY (incremental_loading = True):                     │
│  ─────────────────────────────────────                     │
│  Purpose: Build graph from raw documents                   │
│  Problem: Could cache already-processed docs               │
│           → Would miss new documents added later           │
│  Solution: incremental=True                                │
│            → Process only NEW chunks                       │
│            → Cache reused for efficiency                   │
│                                                            │
│  Use case:                                                 │
│  ├─ Day 1: Add 100 documents → cognify()                   │
│  ├─ Day 2: Add 20 new documents → cognify()                │
│  │  └─ Only process 20 new docs (cached 100)               │
│  └─ Day 3: Add 30 more → cognify()                         │
│     └─ Only process 30 new docs                            │
│                                                            │
│  ─────────────────────────────────────────────────────────  │
│                                                            │
│  MEMIFY (incremental_loading = False):                     │
│  ──────────────────────────────────────                    │
│  Purpose: Enrich existing graph with derived facts         │
│  Problem: Could cache enrichment results                   │
│           → Missing new relationships                      │
│           → Inconsistent derived facts                     │
│  Solution: incremental=False                               │
│            → RE-PROCESS ALL entities                       │
│            → Find new patterns                             │
│            → Add new derived facts                         │
│            → Consistent enrichment                         │
│                                                            │
│  Use case:                                                 │
│  ├─ Memify run 1: 8 entities → Generate 2 derived facts    │
│  ├─ Later: New relationship added to graph                 │
│  ├─ Memify run 2: 8 entities (reprocess ALL)               │
│  │  └─ Find NEW patterns                                   │
│  │  └─ Generate 4 NEW derived facts (more than run 1!)     │
│  │  └─ Full enrichment, not cached                         │
│  └─ Result: Consistent, complete enrichment                │
│                                                            │
│  ─────────────────────────────────────────────────────────  │
│                                                            │
│  REASONING:                                                │
│  ├─ Add/Cognify: Incremental makes sense                   │
│  │  (new data = new processing)                            │
│  │                                                         │
│  └─ Memify: Full re-processing makes sense                 │
│     (enrichment needs FULL context)                        │
│     (new relationships → new derivations)                  │
│     (consistency > performance)                            │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 🎯 Memify vs Cognify vs Add - Quick Comparison

```
┌────────────────┬──────────────────┬────────────────┬────────────────┐
│ Aspect         │ Add              │ Cognify        │ Memify         │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ PURPOSE        │ Ingest raw data  │ Build graph    │ Enrich graph   │
│                │                  │ from docs      │ w/ derived     │
│                │                  │                │ facts          │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ INPUT          │ Files/Text       │ Doc chunks     │ Existing graph │
│                │                  │ (from Add)     │ (from Cognify) │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ PROCESS        │ Chunk → Store    │ Extract → Infer│ Derive → Infer │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ OUTPUT         │ Chunks in SQL    │ Entities +     │ NEW entities + │
│                │ + Vectors        │ edges in Graph │ edges + rules  │
│                │                  │ + Vectors      │ + Vectors      │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ INCREMENTAL    │ True (default)   │ True (default) │ False          │
│ LOADING        │                  │                │ (full reprocess)
│                │                  │                │                │
│ CACHE          │ Used (prev       │ Used (prev     │ Disabled       │
│                │ chunks)          │ entities)      │ (consistency)  │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ RE-RUN         │ Multiple times   │ Multiple times │ Multiple times │
│ BEHAVIOR       │ (adds new data)  │ (adds entities │ (enriches      │
│                │                  │ to new chunks) │ more)          │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ SPEED          │ Fast             │ Medium         │ Medium-Slow    │
│                │ (chunking)       │ (LLM extract)  │ (LLM + full    │
│                │                  │                │ reprocess)     │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ STORAGE WRITE  │ SQL only         │ Graph + Vector │ Graph + Vector │
│                │ + Vector         │ + SQL          │ + SQL          │
├────────────────┼──────────────────┼────────────────┼────────────────┤
│ USE SEQUENCE   │ First            │ Second         │ Third          │
│                │                  │                │                │
│ EXAMPLE        │                  │                │                │
│ WORKFLOW       │ add() →          │ → cognify() →  │ → memify()     │
│                │ File to chunks   │ graph build    │ enrich graph   │
│                │                  │                │                │
└────────────────┴──────────────────┴────────────────┴────────────────┘
```

---

## 🔐 Memify Task Architecture

### How Custom Memify Tasks Work

```
┌──────────────────────────────────────────────────────────┐
│  CUSTOM MEMIFY TASK STRUCTURE                            │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  class MyMemifyTask(BasePipelineTask):                   │
│                                                          │
│    async def execute(self, triplets, chunks, **kwargs): │
│      """                                                 │
│      Input: Triplets from graph + source chunks          │
│      Process: LLM-based enrichment                       │
│      Output: List of new nodes/edges                     │
│      """                                                 │
│      # 1. Prepare context                                │
│      context = self.format_triplets(triplets)            │
│      context += self.format_chunks(chunks)               │
│                                                          │
│      # 2. Call LLM with enrichment prompt                │
│      prompt = f"""                                       │
│      Given these facts:                                  │
│      {context}                                           │
│                                                          │
│      Derive new entities and relationships               │
│      """                                                 │
│                                                          │
│      llm_output = await self.llm.generate(prompt)        │
│                                                          │
│      # 3. Parse LLM output into structured format        │
│      new_entities = self.parse_entities(llm_output)      │
│      new_relations = self.parse_relations(llm_output)    │
│                                                          │
│      # 4. Return for storage                             │
│      return {                                            │
│        "nodes": new_entities,                            │
│        "edges": new_relations                            │
│      }                                                   │
│                                                          │
└──────────────────────────────────────────────────────────┘

Usage:
┌──────────────────────────────────────────────────────────┐
│  custom_task = MyMemifyTask(...)                         │
│                                                          │
│  await cognee.memify(                                    │
│      dataset="shopping_demo",                            │
│      enrichment_tasks=[custom_task]  ← Custom!           │
│  )                                                       │
└──────────────────────────────────────────────────────────┘
```

---

## 📊 After Memify: New Search Capabilities

```
┌──────────────────────────────────────────────────────────┐
│  SEARCH OPTIONS AFTER MEMIFY                             │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Before Memify (basic search):                           │
│  ├─ Find entities: SearchType.ENTITY                     │
│  ├─ Find chunks: SearchType.CHUNK                        │
│  └─ Semantic search: SearchType.SEMANTIC                 │
│                                                          │
│  After Memify (enriched search):                         │
│  ├─ All above, PLUS:                                     │
│  ├─ Find coding rules: SearchType.CODING_RULES           │
│  ├─ Find derived facts: SearchType.DERIVED_FACTS         │
│  ├─ Find hierarchies: SearchType.HIERARCHIES             │
│  ├─ Find derived metrics: SearchType.METRICS             │
│  └─ Complex pattern queries using new nodes/edges        │
│                                                          │
│  Example Query:                                          │
│  ├─ "Find organizations with multiple branches"         │
│  │  (uses new Parent Organization entity)                │
│  ├─ "Which regions does GreenLife cover?"                │
│  │  (uses new Southern Vietnam region entity)            │
│  └─ "What coding rules apply to retail chains?"          │
│     (uses new coding rules from memify)                  │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 🔄 Complete Data Flow: Add → Cognify → Memify → Search

```
┌──────────────────────────────────────────────────────────┐
│  USER JOURNEY: Complete Pipeline                         │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  STAGE 1: ADD                                            │
│  ├─ Input: "data/store_info.txt"                         │
│  ├─ Process: Parse, chunk, embed                         │
│  └─ Output: 2 chunks in SQL + LanceDB                    │
│                                                          │
│  STAGE 2: COGNIFY                                        │
│  ├─ Input: 2 chunks                                      │
│  ├─ Process: Extract 8 entities + 7 relationships        │
│  └─ Output: Knowledge graph in Kuzu + 3 stores           │
│                                                          │
│  STAGE 3: MEMIFY                                         │
│  ├─ Input: 8 entities + 7 relationships                  │
│  ├─ Process: Derive facts (parent org, regions, etc.)    │
│  └─ Output: Enriched graph with +2 entities + 2 edges    │
│                                                          │
│  STAGE 4: SEARCH                                         │
│  ├─ Input: "Find eco-friendly retail chains"             │
│  ├─ Process: Vector + Graph + SQL search (enriched)      │
│  └─ Output: Complete results with derived context        │
│                                                          │
│  RESULT: Richer, more semantically meaningful QA         │
│                                                          │
└──────────────────────────────────────────────────────────┘
```

---

## 💡 Key Takeaways: Memify Deep Dive

```
┌──────────────────────────────────────────────────────────┐
│  MEMIFY ESSENTIAL CONCEPTS                               │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  1️⃣ PURPOSE: Enrich, not create                          │
│     ├─ Add/Cognify: Create graph from raw data           │
│     └─ Memify: Add semantic meaning to existing graph    │
│                                                          │
│  2️⃣ PROCESS: Extract → Derive → Store                   │
│     ├─ Extract: Pull all entities + relationships        │
│     ├─ Derive: Apply LLM tasks for new facts             │
│     └─ Store: Save to all 3 databases                    │
│                                                          │
│  3️⃣ NO INCREMENTAL: Full re-processing                  │
│     ├─ incremental_loading = False                       │
│     ├─ Why: Consistency, find new patterns               │
│     └─ Performance tradeoff worth it                     │
│                                                          │
│  4️⃣ EXTENDABLE: Custom tasks                             │
│     ├─ Define your own enrichment logic                  │
│     ├─ Input: Triplets + chunks                          │
│     └─ Output: New entities + relationships              │
│                                                          │
│  5️⃣ REPEATABLE: Can run multiple times                   │
│     ├─ Each run: Finds additional derived facts          │
│     ├─ Cascading enrichment possible                     │
│     └─ Eventually reaches saturation                     │
│                                                          │
│  6️⃣ STORAGE: Triple write pattern                        │
│     ├─ SQL: metadata + audit trail                       │
│     ├─ Graph: nodes + edges                              │
│     └─ Vector: embeddings for search                     │
│                                                          │
│  7️⃣ SEARCH: Unified enriched results                     │
│     ├─ After memify: More searchable entities            │
│     ├─ Better relationship understanding                 │
│     └─ Richer context in query results                   │
│                                                          │
└──────────────────────────────────────────────────────────┘
```
