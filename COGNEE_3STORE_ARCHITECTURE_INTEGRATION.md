# Cognee 3-Store Architecture: Kết Nối Liền Mạch

## 🎯 Tổng Quan

Cognee sử dụng **3 cơ sở dữ liệu độc lập** nhưng **liên kết chặt chẽ** qua **shared identifiers**:

```
┌─────────────────────────────────────────────────────────┐
│         COGNEE 3-STORE UNIFIED ARCHITECTURE            │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  1️⃣ RELATIONAL STORE (SQLite)                          │
│     ├─ Documents & Metadata                            │
│     ├─ User Management & Permissions                   │
│     ├─ Sessions & Caching                              │
│     └─ [Primary Keys: document_id, chunk_id, user_id]  │
│                                                         │
│  ⬇️  [Shared ID: document_id, chunk_id]                │
│                                                         │
│  2️⃣ VECTOR STORE (LanceDB)                             │
│     ├─ Document Chunks Embeddings                      │
│     ├─ Entity Embeddings                               │
│     ├─ Relationship Embeddings                         │
│     └─ [Vector Search via: vector similarity]          │
│                                                         │
│  ⬇️  [Shared ID: entity_id, document_id]               │
│                                                         │
│  3️⃣ GRAPH STORE (Kuzu)                                 │
│     ├─ Entities (Nodes)                                │
│     ├─ Relationships (Edges)                           │
│     ├─ Entity Types                                    │
│     └─ [Query via: Cypher - relationship traversal]    │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 Chi Tiết: Mỗi Store Lưu Gì?

### 1️⃣ Relational Store (SQLite) - Metadata & Structure

**File:** `./cognee.db`

```
┌──────────────────────────────────────────────┐
│   TABLE: documents                           │
├──────────────────────────────────────────────┤
│ id (PK)  | source_path    | created_at | ... │
│ doc-001  | data/text.txt  | 2024-01-01 |     │
│ doc-002  | data/code.py   | 2024-01-02 |     │
└──────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────┐
│   TABLE: document_chunks                               │
├────────────────────────────────────────────────────────┤
│ id (PK)  | document_id (FK) | text          | position │
│ chunk-01 | doc-001         | "AI is..."    | 0        │
│ chunk-02 | doc-001         | "ML uses..."  | 1        │
└────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│   TABLE: entities                            │
├──────────────────────────────────────────────┤
│ id (PK)  | name        | type      | ...     │
│ ent-001  | "Machine L" | "Concept" | ...     │
│ ent-002  | "John Doe"  | "Person"  | ...     │
└──────────────────────────────────────────────┘

┌──────────────────────────────────────────────┐
│   TABLE: relationships                       │
├──────────────────────────────────────────────┤
│ id (PK)  | source_id | target_id | relation │
│ rel-001  | ent-001   | ent-002   | "author" │
│ rel-002  | ent-001   | ent-003   | "uses"   │
└──────────────────────────────────────────────┘
```

### 2️⃣ Vector Store (LanceDB) - Embeddings

**File:** `./lancedb/`

```
┌────────────────────────────────────────────────────────┐
│   Collection: DocumentChunk_text                       │
├────────────────────────────────────────────────────────┤
│ Row 1:                                                 │
│ ├─ id: "chunk-01"                                      │
│ ├─ vector: [0.21, -0.45, ..., 0.89] (768 dims)       │
│ ├─ text: "AI is transforming technology"              │
│ └─ metadata: {document_id: "doc-001", ...}            │
│                                                        │
│ Row 2:                                                 │
│ ├─ id: "chunk-02"                                      │
│ ├─ vector: [0.12, -0.67, ..., 0.34] (768 dims)       │
│ ├─ text: "Machine learning uses data"                 │
│ └─ metadata: {document_id: "doc-001", ...}            │
└────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────┐
│   Collection: Entity_name                              │
├────────────────────────────────────────────────────────┤
│ Row 1:                                                 │
│ ├─ id: "ent-001"                                       │
│ ├─ vector: [0.34, 0.12, ..., -0.45] (768 dims)       │
│ ├─ name: "Machine Learning"                           │
│ └─ metadata: {entity_id: "ent-001", ...}              │
│                                                        │
│ Row 2:                                                 │
│ ├─ id: "ent-002"                                       │
│ ├─ vector: [0.89, -0.12, ..., 0.56] (768 dims)       │
│ ├─ name: "Artificial Intelligence"                    │
│ └─ metadata: {entity_id: "ent-002", ...}              │
└────────────────────────────────────────────────────────┘
```

### 3️⃣ Graph Store (Kuzu) - Relationships

**File:** Local Kuzu database (embedded)

```
┌────────────────────────────────────────────────────────┐
│           GRAPH: Entities & Relationships              │
├────────────────────────────────────────────────────────┤
│                                                        │
│         [Machine Learning]                            │
│               │                                       │
│               ├─ uses ──→ [Data]                      │
│               │                                       │
│               ├─ part_of ──→ [AI]                     │
│               │                                       │
│               └─ created_by ──→ [John Doe]            │
│                                                        │
│         [AI]                                          │
│          │                                            │
│          ├─ includes ──→ [Machine Learning]           │
│          │                                            │
│          └─ developed_by ──→ [Researcher Team]        │
│                                                        │
│         [Data]                                        │
│          │                                            │
│          └─ used_in ──→ [Machine Learning]            │
│                                                        │
└────────────────────────────────────────────────────────┘

Cypher Query Example:
MATCH (a:Entity)-[r:uses]->(b:Entity)
WHERE a.name = "Machine Learning"
RETURN r, b
```

---

## 🔗 Liên Kết Giữa 3 Stores - Shared IDs

### Ví Dụ Cụ Thể: "Machine Learning" Entity

```
┌─────────────────────────────────────────────────────────┐
│              SHARED ID RELATIONSHIPS                    │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  RELATIONAL (SQLite):                                  │
│  ┌─────────────────────────────────────────┐           │
│  │ Table: entities                         │           │
│  │ ├─ id: ent-001          ← SHARED KEY    │           │
│  │ ├─ name: "Machine Learning"             │           │
│  │ ├─ type: "Concept"                      │           │
│  │ ├─ description: "..."                   │           │
│  │ └─ created_at: 2024-01-01               │           │
│  └─────────────────────────────────────────┘           │
│                ⬇️                                      │
│  (ent-001)                                             │
│                ⬇️                                      │
│  VECTOR (LanceDB):                                     │
│  ┌─────────────────────────────────────────┐           │
│  │ Collection: Entity_name                 │           │
│  │ ├─ id: ent-001          ← SAME KEY      │           │
│  │ ├─ vector: [0.34, ...]  ← 768-dim      │           │
│  │ ├─ name: "Machine Learning"             │           │
│  │ └─ metadata: {entity_id: ent-001}       │           │
│  └─────────────────────────────────────────┘           │
│                ⬇️                                      │
│  (ent-001)                                             │
│                ⬇️                                      │
│  GRAPH (Kuzu):                                         │
│  ┌─────────────────────────────────────────┐           │
│  │ Node: Entity(id: ent-001)               │           │
│  │ ├─ name: "Machine Learning"             │           │
│  │ ├─ type: "Concept"                      │           │
│  │ └─ edges: [uses→Data, part_of→AI, ...]  │           │
│  └─────────────────────────────────────────┘           │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🔄 Data Flow: Thêm Dữ Liệu & Kết Nối

### Bước 1: User Thêm Document

```
┌─────────────────────────────────────────────────────────┐
│  INPUT: text = "AI is transforming technology..."      │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        Step 1: Parsing & Chunking
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  RELATIONAL STORE (SQLite) - Write                      │
├─────────────────────────────────────────────────────────┤
│  INSERT INTO documents:                                 │
│  └─ id: doc-001, source_path: "data/file.txt"          │
│                                                         │
│  INSERT INTO document_chunks:                           │
│  ├─ id: chunk-001, document_id: doc-001                │
│  ├─ text: "AI is transforming technology"              │
│  └─ position: 0                                         │
│                                                         │
│  INSERT INTO document_chunks:                           │
│  ├─ id: chunk-002, document_id: doc-001                │
│  ├─ text: "ML uses data to make predictions"           │
│  └─ position: 1                                         │
└─────────────────────────────────────────────────────────┘
```

### Bước 2: Cognify - Extract Entities & Create Relationships

```
┌─────────────────────────────────────────────────────────┐
│  INPUT: DocumentChunks từ Relational Store              │
│         chunk-001, chunk-002, ...                       │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        Step 2: LLM Extraction (using Ollama)
        "Identify entities and relationships in text"
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  GRAPH STORE (Kuzu) - Write Entities & Relationships    │
├─────────────────────────────────────────────────────────┤
│  CREATE (:Entity {                                      │
│    id: "ent-001"                                        │
│    name: "Machine Learning"                             │
│    type: "Concept"                                      │
│  })                                                     │
│                                                         │
│  CREATE (:Entity {                                      │
│    id: "ent-002"                                        │
│    name: "Data"                                         │
│    type: "Concept"                                      │
│  })                                                     │
│                                                         │
│  CREATE (ent-001)-[:uses]->(ent-002)                    │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        Step 3: Store Entity Metadata in Relational
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  RELATIONAL STORE (SQLite) - Write Entity Metadata      │
├─────────────────────────────────────────────────────────┤
│  INSERT INTO entities:                                  │
│  ├─ id: ent-001                                         │
│  ├─ name: "Machine Learning"                            │
│  ├─ type: "Concept"                                     │
│  ├─ source_document_id: doc-001  ← LINK BACK           │
│  └─ extracted_by: "LLM"                                │
│                                                         │
│  INSERT INTO relationships:                             │
│  ├─ id: rel-001                                         │
│  ├─ source_id: ent-001                                  │
│  ├─ target_id: ent-002                                  │
│  ├─ relation_type: "uses"                               │
│  └─ source_chunk_id: chunk-001  ← LINK BACK            │
└─────────────────────────────────────────────────────────┘
```

### Bước 3: Generate Embeddings & Index

```
┌─────────────────────────────────────────────────────────┐
│  INPUT: All texts from Relational Store                 │
│  - Document chunks                                      │
│  - Entity names                                         │
│  - Entity descriptions                                  │
└─────────────────────────────────────────────────────────┘
                      ⬇️
      Step 4: Embedding Generation (nomic-embed-text)
              Each text → 768-dimensional vector
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  VECTOR STORE (LanceDB) - Write Collections             │
├─────────────────────────────────────────────────────────┤
│  Table: DocumentChunk_text                              │
│  ├─ id: chunk-001                                       │
│  ├─ vector: [0.21, -0.45, ..., 0.89]                   │
│  ├─ text: "AI is transforming technology"              │
│  └─ metadata: {document_id: doc-001}  ← LINK BACK      │
│                                                         │
│  Table: Entity_name                                     │
│  ├─ id: ent-001                                         │
│  ├─ vector: [0.34, 0.12, ..., -0.45]                   │
│  ├─ name: "Machine Learning"                            │
│  └─ metadata: {entity_id: ent-001}  ← LINK BACK        │
│                                                         │
│  Table: Entity_description                              │
│  ├─ id: ent-001_desc                                    │
│  ├─ vector: [0.56, -0.23, ..., 0.78]                   │
│  ├─ description: "Process using data to..."            │
│  └─ metadata: {entity_id: ent-001}  ← LINK BACK        │
└─────────────────────────────────────────────────────────┘
```

---

## 🔍 Query Flow: Tìm Kiếm Liền Mạch Qua 3 Stores

### Sơ Đồ Query: "Tìm về Machine Learning"

```
┌─────────────────────────────────────────────────────────┐
│  USER QUERY: "Machine Learning"                         │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        PHASE 1: Vector Similarity Search
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  VECTOR STORE (LanceDB) - Similarity Search             │
├─────────────────────────────────────────────────────────┤
│  1. Generate query embedding: "ML" → [q1, q2, ..., q768]│
│                                                         │
│  2. Search in all collections:                          │
│     Collection: Entity_name                             │
│     ├─ Score 0.95: "Machine Learning" (ent-001)        │
│     ├─ Score 0.87: "Learning Models" (ent-005)         │
│     └─ Score 0.72: "ML Algorithms" (ent-010)           │
│                                                         │
│     Collection: DocumentChunk_text                      │
│     ├─ Score 0.91: "ML uses data..." (chunk-001)       │
│     ├─ Score 0.84: "Learning is key..." (chunk-005)    │
│     └─ Score 0.68: "Technology uses..." (chunk-012)    │
│                                                         │
│  3. Return metadata with IDs: [ent-001, ent-005, ent-10,│
│                                 chunk-001, chunk-005]   │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        PHASE 2: Enrich with Relational Metadata
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  RELATIONAL STORE (SQLite) - Join & Enrich             │
├─────────────────────────────────────────────────────────┤
│  1. Lookup entity details:                              │
│     SELECT * FROM entities WHERE id IN (ent-001, ...);  │
│     ├─ ent-001: name="Machine Learning",               │
│     │           type="Concept",                         │
│     │           description="Process using data..."     │
│     │                                                   │
│     └─ ent-005: name="Learning Models",                │
│                 type="Concept",                         │
│                 description="Statistical models..."    │
│                                                         │
│  2. Lookup chunk details:                               │
│     SELECT * FROM document_chunks WHERE id IN (...);    │
│     ├─ chunk-001: text="ML uses data...",              │
│     │             document_id=doc-001,                  │
│     │             position=0                            │
│     │                                                   │
│     └─ chunk-005: text="Learning is key...",            │
│                   document_id=doc-002,                  │
│                   position=2                            │
│                                                         │
│  3. Lookup source documents:                            │
│     SELECT * FROM documents WHERE id IN (doc-001, ...); │
│     ├─ doc-001: source="data/file1.txt"                │
│     └─ doc-002: source="data/file2.txt"                │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        PHASE 3: Graph Traversal - Find Related Entities
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  GRAPH STORE (Kuzu) - Relationship Traversal            │
├─────────────────────────────────────────────────────────┤
│  For each found entity (ent-001, ent-005, ...):         │
│                                                         │
│  1. Direct relationships (depth-1):                     │
│     MATCH (a:Entity)-[r]->(b:Entity)                    │
│     WHERE a.id IN ['ent-001', 'ent-005', ...]          │
│     RETURN a, r, b                                      │
│                                                         │
│     Results:                                            │
│     ├─ ent-001 --[uses]--> ent-002 (Data)              │
│     ├─ ent-001 --[part_of]--> ent-003 (AI)             │
│     ├─ ent-001 --[created_by]--> ent-004 (Researcher)  │
│     │                                                   │
│     └─ ent-005 --[similar_to]--> ent-001               │
│                                                         │
│  2. Reverse relationships (depth-1):                    │
│     MATCH (a:Entity)-[r]->(b:Entity)                    │
│     WHERE b.id IN ['ent-001', 'ent-005', ...]          │
│     RETURN a, r, b                                      │
│                                                         │
│     Results:                                            │
│     ├─ ent-003 (AI) --[includes]--> ent-001 (ML)       │
│     └─ ent-002 (Data) --[used_in]--> ent-001 (ML)      │
│                                                         │
│  3. Enrich: Lookup entity info for all related entities │
│     SELECT * FROM entities WHERE id IN (...related...); │
└─────────────────────────────────────────────────────────┘
                      ⬇️
        PHASE 4: Merge & Rank Results
                      ⬇️
┌─────────────────────────────────────────────────────────┐
│  FINAL RESULT SET - Unified from 3 Stores              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Direct Hits (Vector Similarity):                       │
│  ├─ [1] Machine Learning (ent-001)                      │
│  │     Score: 0.95 | Type: Concept                      │
│  │     Description: "Process using data..."             │
│  │     Source: data/file1.txt                           │
│  │     From Collection: Entity_name                     │
│  │                                                      │
│  └─ [2] Learning Models (ent-005)                       │
│        Score: 0.87 | Type: Concept                      │
│        Description: "Statistical models..."             │
│        Source: data/file2.txt                           │
│                                                         │
│  Content Hits (Chunk Relevance):                        │
│  ├─ [3] Chunk from doc-001 (chunk-001)                 │
│  │     Score: 0.91 | Text: "ML uses data..."           │
│  │     Position: 0                                      │
│  │                                                      │
│  └─ [4] Chunk from doc-002 (chunk-005)                 │
│        Score: 0.84 | Text: "Learning is key..."        │
│        Position: 2                                      │
│                                                         │
│  Related Entities (Graph Traversal):                    │
│  ├─ [5] Data (ent-002)                                  │
│  │     Relationship: "Machine Learning --[uses]--> Data"│
│  │     Source: Graph                                    │
│  │                                                      │
│  ├─ [6] AI (ent-003)                                    │
│  │     Relationship: "Machine Learning --[part_of]-->"  │
│  │     Source: Graph                                    │
│  │                                                      │
│  └─ [7] Researcher (ent-004)                            │
│        Relationship: "Machine Learning --[created_by]-->"│
│        Source: Graph                                    │
│                                                         │
└─────────────────────────────────────────────────────────┘
                      ⬇️
            Return Top-K Results to User
```

---

## 📋 Chi Tiết: Cách Các Store Liên Kết

### 1. Through IDs (Primary Keys)

```
┌─────────────────────────────────────────────────────────┐
│  LINK TYPE 1: Direct ID Mapping                         │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Relational → Vector                                    │
│  ├─ Entity (Relational): id = "ent-001"                │
│  └─ Entity (Vector): id = "ent-001"  ← SAME ID        │
│                                                         │
│  Vector → Graph                                         │
│  ├─ Entity Name (Vector): id = "ent-001"              │
│  └─ Entity (Graph): id = "ent-001"  ← SAME ID         │
│                                                         │
│  Document → Chunk                                       │
│  ├─ Document (Relational): id = "doc-001"             │
│  └─ Chunk (Relational): document_id = "doc-001"       │
│  └─ Chunk (Vector): metadata.document_id = "doc-001"  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 2. Through Metadata (Reverse Lookup)

```
┌─────────────────────────────────────────────────────────┐
│  LINK TYPE 2: Metadata References                       │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  Vector Collection Row:                                 │
│  {                                                      │
│    "id": "chunk-001",                                  │
│    "text": "...",                                       │
│    "vector": [...],                                    │
│    "metadata": {                                        │
│      "document_id": "doc-001",    ← Can lookup in SQL   │
│      "chunk_index": 0,                                  │
│      "entity_ids": ["ent-001", "ent-002"]  ← Graph ref │
│    }                                                    │
│  }                                                      │
│                                                         │
│  Lookup Flow:                                           │
│  Vector Result → metadata.document_id → SQL Query →    │
│  Return document details                               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### 3. Through Intermediate Tables

```
┌─────────────────────────────────────────────────────────┐
│  LINK TYPE 3: Junction Tables                           │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  TABLE: chunk_entity_mapping                           │
│  ├─ chunk_id: "chunk-001"                              │
│  ├─ entity_id: "ent-001"     ← Links Vector→Graph     │
│  └─ position_in_text: 0                                │
│                                                         │
│  TABLE: entity_chunk_context                           │
│  ├─ entity_id: "ent-001"                               │
│  ├─ chunk_id: "chunk-001"    ← Context from chunks     │
│  └─ confidence: 0.95                                   │
│                                                         │
│  Usage:                                                │
│  When searching for entity ent-001 →                   │
│  1. Vector search in Entity_name                       │
│  2. Join with chunk_entity_mapping                     │
│  3. Get source chunks from DocumentChunk_text          │
│  4. Return complete context                            │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 Thực Tế: Query Execution Path

### Ví Dụ 1: Simple Entity Search

```
User Query: "Find Machine Learning"

┌──────────────────────────────────────┐
│ VECTOR STORE                         │
├──────────────────────────────────────┤
│ 1. Generate embedding for "ML"       │
│ 2. Search Entity_name collection     │
│ 3. Get: ent-001 (score: 0.95)        │
│ 4. Return: {id: ent-001, metadata}   │
└──────────────────────────────────────┘
         ⬇️ (use ent-001)
┌──────────────────────────────────────┐
│ RELATIONAL STORE                     │
├──────────────────────────────────────┤
│ SELECT * FROM entities               │
│ WHERE id = 'ent-001'                 │
│                                      │
│ Result: {                            │
│   id: ent-001,                       │
│   name: "Machine Learning",          │
│   type: "Concept",                   │
│   description: "...",                │
│   confidence: 0.98                   │
│ }                                    │
└──────────────────────────────────────┘
         ⬇️ (use ent-001)
┌──────────────────────────────────────┐
│ GRAPH STORE                          │
├──────────────────────────────────────┤
│ MATCH (e:Entity)-[r]-(b)             │
│ WHERE e.id = 'ent-001'               │
│                                      │
│ Result: Relationships                │
│ ├─ --[uses]--> Data                 │
│ ├─ --[part_of]--> AI                │
│ └─ <--[created_by]-- Researcher     │
└──────────────────────────────────────┘

FINAL RESULT:
{
  entity: {name: "ML", type: "Concept", ...},
  related_entities: [{name: "Data", ...}, ...],
  source_chunks: ["chunk-001", "chunk-003", ...],
  confidence_score: 0.95
}
```

### Ví Dụ 2: Complex Search with Context

```
User Query: "What data does Machine Learning use?"

┌──────────────────────────────────────┐
│ VECTOR STORE - Multi-Collection      │
├──────────────────────────────────────┤
│ Search in:                           │
│ 1. Entity_name for "ML"              │
│    → ent-001                         │
│                                      │
│ 2. Entity_name for "data"            │
│    → ent-002                         │
│                                      │
│ 3. DocumentChunk_text for context    │
│    → chunk-001, chunk-003            │
└──────────────────────────────────────┘
         ⬇️
┌──────────────────────────────────────┐
│ GRAPH STORE - Find Relationship      │
├──────────────────────────────────────┤
│ MATCH (ml)-[r]->(data)               │
│ WHERE ml.id = 'ent-001'              │
│   AND data.id = 'ent-002'            │
│                                      │
│ Result: [uses] relationship found    │
│ Relationship type: "uses"            │
│ Confidence: 0.92                     │
└──────────────────────────────────────┘
         ⬇️
┌──────────────────────────────────────┐
│ RELATIONAL STORE - Context           │
├──────────────────────────────────────┤
│ 1. Get relationship details          │
│ 2. Get source chunks:                │
│    SELECT * FROM document_chunks     │
│    WHERE id IN ('chunk-001', ...)    │
│                                      │
│ Result: Original text context        │
│ "ML uses data to make predictions"   │
└──────────────────────────────────────┘

FINAL ANSWER:
Machine Learning uses Data (relationship: 0.92)
- Source: "ML uses data to make predictions"
- Evidence chunks: 2
- Document: data/file1.txt
```

---

## 🔄 Synchronization: Ba Store Cập Nhật Cùng Lúc

```
┌────────────────────────────────────────────┐
│  ADD NEW DATA                              │
└────────────────────────────────────────────┘
              ⬇️
┌──────────────────────────────────────────┐
│  RELATIONAL (SQLite)                     │
├──────────────────────────────────────────┤
│  INSERT documents ✅                     │
│  INSERT document_chunks ✅                │
│  INSERT user_session_logs ✅              │
└──────────────────────────────────────────┘
    ⬇️ (async after insert)
┌──────────────────────────────────────────┐
│  COGNIFY PHASE 1: GRAPH                  │
├──────────────────────────────────────────┤
│  Use LLM to extract entities ✅          │
│  Use LLM to extract relationships ✅     │
│  CREATE nodes in Kuzu ✅                 │
│  CREATE edges in Kuzu ✅                 │
│  UPDATE Relational with entity IDs ✅    │
└──────────────────────────────────────────┘
    ⬇️ (parallel)
┌──────────────────────────────────────────┐
│  COGNIFY PHASE 2: VECTOR                 │
├──────────────────────────────────────────┤
│  Generate embeddings (all texts) ✅      │
│  Create LanceDB collections ✅           │
│  Index all vectors ✅                    │
│  Link vectors to IDs in metadata ✅      │
└──────────────────────────────────────────┘

CONSISTENCY GUARANTEE:
- All 3 stores use SAME entity_id (ent-001)
- All 3 stores use SAME document_id (doc-001)
- All metadata in Vector has references to SQL
- All Graph nodes have SQL records

→ Khi query, có thể safely jump giữa stores
```

---

## 🎯 Query Logic Matrix

```
┌──────────────────────┬──────────────┬────────────────┬─────────────┐
│ Query Type           │ Start Store  │ Secondary      │ Tertiary    │
├──────────────────────┼──────────────┼────────────────┼─────────────┤
│ Semantic Search      │ Vector       │ Relational     │ Graph       │
│ (similarity)         │ (embedding)  │ (metadata)     │ (context)   │
│                      │              │                │             │
│ Entity Lookup        │ Relational   │ Vector         │ Graph       │
│ (by name/ID)         │ (direct key) │ (verify)       │ (relations) │
│                      │              │                │             │
│ Relationship Query   │ Graph        │ Relational     │ Vector      │
│ (find connections)   │ (edges)      │ (metadata)     │ (context)   │
│                      │              │                │             │
│ Context Search       │ Vector       │ Relational     │ Graph       │
│ (with context)       │ (chunks)     │ (full text)    │ (related)   │
│                      │              │                │             │
│ Traverse Path        │ Graph        │ Relational     │ Vector      │
│ (A → B → C)          │ (traverse)   │ (details)      │ (ranking)   │
│                      │              │                │             │
│ Full Text Search     │ Relational   │ Vector         │ Graph       │
│ (exact match)        │ (SQL LIKE)   │ (semantic)     │ (relations) │
│                      │              │                │             │
└──────────────────────┴──────────────┴────────────────┴─────────────┘
```

---

## 💡 Key Takeaways

### ✅ Thế Mạnh của 3-Store

1. **Semantic Search (Vector)**

   - Similarity matching
   - Fuzzy understanding
   - Context-aware

2. **Structured Queries (Graph)**

   - Relationship traversal
   - Pattern matching
   - Multi-hop reasoning

3. **Metadata & Audit (Relational)**
   - Transaction support
   - Access control
   - Historical tracking

### 🔗 Liên Kết Liền Mạch

- **Same IDs**: ent-001 exist in all 3 stores
- **Metadata References**: Vector rows link back to SQL
- **Graph as Schema**: Graph defines entity structure
- **Relational as Audit**: SQL tracks all operations

### 🚀 Query Flow

1. **Start** in most suitable store
2. **Get IDs** from initial results
3. **Cross-reference** to other stores
4. **Enrich** with metadata & context
5. **Rank** and return to user
