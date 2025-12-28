# Cognee Data Processing Flow: Từ Text Đến 3 Stores

## 📍 Input: Raw Text

```
INPUT TEXT:
"GreenLife Mart là chuỗi cửa hàng tiện lợi theo định hướng
"Sống xanh – Mua sắm xanh", chuyên cung cấp sản phẩm an toàn,
thân thiện môi trường và đáp ứng nhu cầu tiêu dùng nhanh tại đô thị.
Thành lập từ năm 2016, hiện GreenLife Mart có hơn 120 chi nhánh
trên toàn quốc, từ Hà Nội, Đà Nẵng đến TP.HCM."
```

---

## ⚙️ PHASE 1: Data Ingestion (`await cognee.add(text)`)

### Step 1.1: Parse Input

```
┌─────────────────────────────────────────────────────────────┐
│  User Code: await cognee.add("data/store_info.txt")        │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  Cognee Internal Processing:                                │
│                                                             │
│  1. Detect input type: FILE or TEXT?                        │
│     → "data/store_info.txt" = FILE                          │
│                                                             │
│  2. Read file content:                                      │
│     → Load entire text from file                            │
│                                                             │
│  3. Create source reference:                                │
│     source_path = "data/store_info.txt"                     │
│     source_type = "file"                                    │
│     timestamp = datetime.now()                              │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  CREATE DOCUMENT RECORD:                                    │
│                                                             │
│  document_id = "doc-uuid-001"  ← Generated UUID              │
│  source_path = "data/store_info.txt"                        │
│  file_size = 4.2 KB                                         │
│  created_at = 2024-12-28 10:30:00                           │
│  status = "processing"                                      │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    SAVE TO: RELATIONAL
                    (SQLite: documents table)
                    ✅ doc-uuid-001 created
```

### Step 1.2: Text Chunking

```
┌─────────────────────────────────────────────────────────────┐
│  CHUNKING STRATEGY (Cognee default):                        │
│                                                             │
│  - Max chunk size: ~500-1000 characters                     │
│  - Overlap: 50-100 characters (to preserve context)         │
│  - Split by: sentences/paragraphs + character limit         │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  FULL TEXT (4,200 chars):                                   │
│                                                             │
│  "GreenLife Mart là chuỗi cửa hàng tiện lợi theo định hướng │
│   "Sống xanh – Mua sắm xanh", chuyên cung cấp sản phẩm      │
│   an toàn, thân thiện môi trường và đáp ứng nhu cầu tiêu    │
│   dùng nhanh tại đô thị. Thành lập từ năm 2016, hiện        │
│   GreenLife Mart có hơn 120 chi nhánh trên toàn quốc,        │
│   từ Hà Nội, Đà Nẵng đến TP.HCM."                           │
│                                                             │
│  ↓↓↓ SPLIT INTO CHUNKS ↓↓↓                                 │
│                                                             │
│  CHUNK-0 (position: 0):                                     │
│  "GreenLife Mart là chuỗi cửa hàng tiện lợi theo định hướng │
│   "Sống xanh – Mua sắm xanh", chuyên cung cấp sản phẩm      │
│   an toàn, thân thiện môi trường..."                        │
│  (890 chars)                                                │
│                                                             │
│  CHUNK-1 (position: 1):                                     │
│  "...đáp ứng nhu cầu tiêu dùng nhanh tại đô thị. Thành lập  │
│   từ năm 2016, hiện GreenLife Mart có hơn 120 chi nhánh     │
│   trên toàn quốc, từ Hà Nội, Đà Nẵng đến TP.HCM."           │
│  (750 chars)                                                │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  CREATE CHUNK RECORDS (2 chunks):                           │
│                                                             │
│  CHUNK-0:                                                   │
│  ├─ id: "chunk-uuid-001"                                    │
│  ├─ document_id: "doc-uuid-001"  ← Link back                │
│  ├─ position: 0                                             │
│  ├─ text: "GreenLife Mart là chuỗi..."                      │
│  ├─ character_count: 890                                    │
│  ├─ created_at: 2024-12-28 10:30:01                         │
│  └─ status: "indexed"                                       │
│                                                             │
│  CHUNK-1:                                                   │
│  ├─ id: "chunk-uuid-002"                                    │
│  ├─ document_id: "doc-uuid-001"  ← Link back                │
│  ├─ position: 1                                             │
│  ├─ text: "...đáp ứng nhu cầu..."                           │
│  ├─ character_count: 750                                    │
│  ├─ created_at: 2024-12-28 10:30:01                         │
│  └─ status: "indexed"                                       │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    SAVE TO: RELATIONAL
                    (SQLite: document_chunks table)
                    ✅ chunk-uuid-001 created
                    ✅ chunk-uuid-002 created
```

### Step 1.3: Summary

```
PHASE 1 RESULT:
═══════════════════════════════════════════════════════════════

RELATIONAL STORE (SQLite):
✅ documents table:
   - doc-uuid-001 {source, timestamp, status}

✅ document_chunks table:
   - chunk-uuid-001 {document_id, position, text}
   - chunk-uuid-002 {document_id, position, text}

Status: 2 chunks ready for processing
```

---

## 🧠 PHASE 2: Cognification (`await cognee.cognify()`)

### Step 2.1: Generate Embeddings for Chunks

```
┌─────────────────────────────────────────────────────────────┐
│  INPUT: 2 Document Chunks                                   │
│                                                             │
│  chunk-uuid-001: "GreenLife Mart là chuỗi cửa hàng..."     │
│  chunk-uuid-002: "...đáp ứng nhu cầu tiêu dùng nhanh..."   │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  EMBEDDING GENERATION:                                      │
│                                                             │
│  Model: nomic-embed-text (via Ollama localhost:8317)        │
│  Dimensions: 768                                            │
│  Batch processing: Both chunks at once                      │
│                                                             │
│  Chunk-0 text:                                              │
│  "GreenLife Mart là chuỗi cửa hàng tiện lợi..."           │
│        ⬇️ Ollama nomic-embed-text                           │
│  Vector: [0.234, -0.456, 0.123, ..., 0.789] (768 dims)    │
│                                                             │
│  Chunk-1 text:                                              │
│  "...đáp ứng nhu cầu tiêu dùng nhanh tại đô thị..."       │
│        ⬇️ Ollama nomic-embed-text                           │
│  Vector: [0.145, -0.234, 0.567, ..., 0.456] (768 dims)    │
└─────────────────────────────────────────────────────────────┘
```

### Step 2.2: Extract Entities Using LLM

```
┌─────────────────────────────────────────────────────────────┐
│  LLM PROMPT SENT TO OLLAMA (mistral model):                 │
│                                                             │
│  "Extract entities from this text:                          │
│   "GreenLife Mart là chuỗi cửa hàng tiện lợi theo định      │
│   hướng "Sống xanh – Mua sắm xanh", chuyên cung cấp...      │
│                                                             │
│   Find:                                                     │
│   1. ORGANIZATION entities                                  │
│   2. CONCEPT/CATEGORY entities                              │
│   3. LOCATION entities                                      │
│   4. NUMBER/METRIC entities                                 │
│                                                             │
│   Return JSON format:                                       │
│   {                                                         │
│     "entities": [                                           │
│       {"name": "...", "type": "...", "description": "..."}  │
│     ]                                                       │
│   }"                                                        │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    LLM RESPONSE:
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  EXTRACTED ENTITIES:                                        │
│                                                             │
│  Entity-1:                                                  │
│  ├─ name: "GreenLife Mart"                                  │
│  ├─ type: "Organization"                                   │
│  ├─ description: "Chuỗi cửa hàng tiện lợi theo định hướng   │
│  │  Sống xanh - Mua sắm xanh"                              │
│  └─ confidence: 0.98                                        │
│                                                             │
│  Entity-2:                                                  │
│  ├─ name: "Sống xanh - Mua sắm xanh"                        │
│  ├─ type: "Concept"                                         │
│  ├─ description: "Định hướng kinh doanh của GreenLife"      │
│  └─ confidence: 0.95                                        │
│                                                             │
│  Entity-3:                                                  │
│  ├─ name: "Thân thiện môi trường"                           │
│  ├─ type: "Attribute"                                       │
│  ├─ description: "Đặc tính sản phẩm"                        │
│  └─ confidence: 0.92                                        │
│                                                             │
│  Entity-4:                                                  │
│  ├─ name: "Hà Nội"                                          │
│  ├─ type: "Location"                                        │
│  ├─ description: "Thành phố"                                │
│  └─ confidence: 0.99                                        │
│                                                             │
│  Entity-5:                                                  │
│  ├─ name: "Đà Nẵng"                                         │
│  ├─ type: "Location"                                        │
│  ├─ description: "Thành phố"                                │
│  └─ confidence: 0.99                                        │
│                                                             │
│  Entity-6:                                                  │
│  ├─ name: "TP.HCM"                                          │
│  ├─ type: "Location"                                        │
│  ├─ description: "Thành phố Hồ Chí Minh"                    │
│  └─ confidence: 0.99                                        │
│                                                             │
│  Entity-7:                                                  │
│  ├─ name: "120"                                             │
│  ├─ type: "Metric"                                          │
│  ├─ description: "Số chi nhánh"                             │
│  └─ confidence: 0.96                                        │
│                                                             │
│  Entity-8:                                                  │
│  ├─ name: "2016"                                            │
│  ├─ type: "Date"                                            │
│  ├─ description: "Năm thành lập"                            │
│  └─ confidence: 0.97                                        │
└─────────────────────────────────────────────────────────────┘
```

### Step 2.3: Extract Relationships

```
┌─────────────────────────────────────────────────────────────┐
│  LLM PROMPT (for relationships):                            │
│                                                             │
│  "Find relationships between entities:                      │
│   GreenLife Mart, Sống xanh, Hà Nội, Đà Nẵng, TP.HCM,      │
│   120, 2016, ...                                            │
│                                                             │
│   Return:                                                   │
│   [                                                         │
│     {source: "...", target: "...", relation: "..."}         │
│   ]"                                                        │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    LLM RESPONSE:
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  EXTRACTED RELATIONSHIPS:                                   │
│                                                             │
│  Rel-1:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "Sống xanh - Mua sắm xanh"                      │
│  ├─ relation: "follows_directive"                           │
│  └─ confidence: 0.96                                        │
│                                                             │
│  Rel-2:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "Thân thiện môi trường"                         │
│  ├─ relation: "provides_products_with_attribute"            │
│  └─ confidence: 0.94                                        │
│                                                             │
│  Rel-3:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "Hà Nội"                                        │
│  ├─ relation: "has_branch_in"                               │
│  └─ confidence: 0.97                                        │
│                                                             │
│  Rel-4:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "Đà Nẵng"                                       │
│  ├─ relation: "has_branch_in"                               │
│  └─ confidence: 0.97                                        │
│                                                             │
│  Rel-5:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "TP.HCM"                                        │
│  ├─ relation: "has_branch_in"                               │
│  └─ confidence: 0.97                                        │
│                                                             │
│  Rel-6:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "120"                                           │
│  ├─ relation: "has_branch_count"                            │
│  └─ confidence: 0.95                                        │
│                                                             │
│  Rel-7:                                                     │
│  ├─ source: "GreenLife Mart"                                │
│  ├─ target: "2016"                                          │
│  ├─ relation: "founded_in"                                  │
│  └─ confidence: 0.98                                        │
└─────────────────────────────────────────────────────────────┘
```

### Step 2.4: Create IDs & Store Entities

```
┌─────────────────────────────────────────────────────────────┐
│  CREATE ENTITY RECORDS:                                     │
│                                                             │
│  Entity-1 → ent-uuid-001 "GreenLife Mart"                   │
│  Entity-2 → ent-uuid-002 "Sống xanh - Mua sắm xanh"         │
│  Entity-3 → ent-uuid-003 "Thân thiện môi trường"            │
│  Entity-4 → ent-uuid-004 "Hà Nội"                           │
│  Entity-5 → ent-uuid-005 "Đà Nẵng"                          │
│  Entity-6 → ent-uuid-006 "TP.HCM"                           │
│  Entity-7 → ent-uuid-007 "120"                              │
│  Entity-8 → ent-uuid-008 "2016"                             │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    SAVE TO: RELATIONAL
                    (SQLite: entities table)
```

### Step 2.5: Store Relationships in Graph

```
┌─────────────────────────────────────────────────────────────┐
│  STORE IN GRAPH DATABASE (Kuzu):                            │
│                                                             │
│  CREATE Nodes:                                              │
│  ├─ (:Entity {id: 'ent-uuid-001', name: 'GreenLife Mart'})  │
│  ├─ (:Entity {id: 'ent-uuid-002', name: 'Sống xanh...'})    │
│  ├─ (:Entity {id: 'ent-uuid-003', name: 'Thân thiện...'})   │
│  ├─ (:Entity {id: 'ent-uuid-004', name: 'Hà Nội'})          │
│  ├─ (:Entity {id: 'ent-uuid-005', name: 'Đà Nẵng'})         │
│  ├─ (:Entity {id: 'ent-uuid-006', name: 'TP.HCM'})          │
│  ├─ (:Entity {id: 'ent-uuid-007', name: '120'})             │
│  └─ (:Entity {id: 'ent-uuid-008', name: '2016'})            │
│                                                             │
│  CREATE Relationships:                                      │
│  ├─ (ent-001)-[follows_directive]->(ent-002)                │
│  ├─ (ent-001)-[provides_products_with_attribute]->(ent-003) │
│  ├─ (ent-001)-[has_branch_in]->(ent-004)                    │
│  ├─ (ent-001)-[has_branch_in]->(ent-005)                    │
│  ├─ (ent-001)-[has_branch_in]->(ent-006)                    │
│  ├─ (ent-001)-[has_branch_count]->(ent-007)                 │
│  └─ (ent-001)-[founded_in]->(ent-008)                       │
│                                                             │
│  GRAPH VIEW:                                                │
│                                                             │
│                  [Sống xanh]                                │
│                      ↗️                                     │
│           [GreenLife Mart] ←─── [Thân thiện]                │
│           ↙️  ↙️  ↙️                                        │
│      [Hà Nội] [Đà Nẵng] [TP.HCM]                            │
│           └─→ [120 branches]                                │
│           └─→ [Founded 2016]                                │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    SAVE TO: GRAPH
                    (Kuzu: Entity nodes + edges)
                    ✅ 8 nodes created
                    ✅ 7 edges created
```

### Step 2.6: Update Relational with Relationships

```
┌─────────────────────────────────────────────────────────────┐
│  STORE RELATIONSHIPS IN RELATIONAL (SQLite):                │
│                                                             │
│  relationships table:                                       │
│                                                             │
│  rel-uuid-001:                                              │
│  ├─ id: rel-uuid-001                                        │
│  ├─ source_id: ent-uuid-001                                 │
│  ├─ target_id: ent-uuid-002                                 │
│  ├─ relation_type: "follows_directive"                      │
│  ├─ source_chunk_id: chunk-uuid-001                         │
│  ├─ confidence: 0.96                                        │
│  └─ created_at: 2024-12-28 10:30:05                         │
│                                                             │
│  rel-uuid-002:                                              │
│  ├─ id: rel-uuid-002                                        │
│  ├─ source_id: ent-uuid-001                                 │
│  ├─ target_id: ent-uuid-003                                 │
│  ├─ relation_type: "provides_products_with_attribute"       │
│  ├─ source_chunk_id: chunk-uuid-001                         │
│  ├─ confidence: 0.94                                        │
│  └─ created_at: 2024-12-28 10:30:05                         │
│                                                             │
│  ... (5 more relationships) ...                             │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
                    SAVE TO: RELATIONAL
                    (SQLite: relationships table)
                    ✅ 7 relationships created
```

### Step 2.7: Summary so far

```
PHASE 2 RESULT:
═══════════════════════════════════════════════════════════════

RELATIONAL STORE (SQLite):
✅ entities table: 8 entities
   - ent-uuid-001: GreenLife Mart
   - ent-uuid-002: Sống xanh...
   - ent-uuid-003: Thân thiện...
   - ent-uuid-004: Hà Nội
   - ent-uuid-005: Đà Nẵng
   - ent-uuid-006: TP.HCM
   - ent-uuid-007: 120
   - ent-uuid-008: 2016

✅ relationships table: 7 relationships

GRAPH STORE (Kuzu):
✅ 8 Entity nodes created
✅ 7 relationship edges created

Status: Ready for vector indexing
```

---

## 🔍 PHASE 3: Vector Indexing

### Step 3.1: Generate Entity Embeddings

```
┌─────────────────────────────────────────────────────────────┐
│  INPUT: 8 Entities (names + descriptions)                  │
│                                                             │
│  ent-uuid-001: "GreenLife Mart"                             │
│  ent-uuid-002: "Sống xanh - Mua sắm xanh"                   │
│  ent-uuid-003: "Thân thiện môi trường"                      │
│  ... (5 more)                                               │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  EMBEDDING GENERATION (continued from Phase 2):             │
│                                                             │
│  Each entity field gets embedded:                           │
│                                                             │
│  For ent-uuid-001:                                          │
│  - name: "GreenLife Mart"                                   │
│    → Vector: [0.234, -0.456, ..., 0.789] (768 dims)       │
│                                                             │
│  - description: "Chuỗi cửa hàng tiện lợi..."               │
│    → Vector: [0.145, -0.234, ..., 0.456] (768 dims)       │
│                                                             │
│  For ent-uuid-002:                                          │
│  - name: "Sống xanh - Mua sắm xanh"                        │
│    → Vector: [0.567, 0.123, ..., 0.890] (768 dims)        │
│                                                             │
│  ... (similar for other entities)                          │
│                                                             │
│  TOTAL EMBEDDINGS:                                          │
│  - 2 DocumentChunk embeddings (from text chunks)            │
│  - 8 Entity name embeddings                                 │
│  - 8 Entity description embeddings                          │
│  ────────────────────────────────────────                  │
│  = 18 total embeddings to store                             │
└─────────────────────────────────────────────────────────────┘
```

### Step 3.2: Create Collections in LanceDB

```
┌─────────────────────────────────────────────────────────────┐
│  LanceDB COLLECTION CREATION:                               │
│                                                             │
│  Based on DataPoint index_fields:                           │
│                                                             │
│  DocumentChunk (index_fields: ["text"]):                    │
│  └─ Collection: DocumentChunk_text                          │
│                                                             │
│  Entity (index_fields: ["name", "description"]):            │
│  ├─ Collection: Entity_name                                 │
│  └─ Collection: Entity_description                          │
│                                                             │
│  TOTAL COLLECTIONS: 3                                       │
└─────────────────────────────────────────────────────────────┘
                          ⬇️
┌─────────────────────────────────────────────────────────────┐
│  POPULATE Collections:                                      │
└─────────────────────────────────────────────────────────────┘
```

### Step 3.3: Insert Embeddings into Collections

```
┌───────────────────────────────────────────────────────────────┐
│  Collection: DocumentChunk_text                               │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  Row 1:                                                       │
│  {                                                            │
│    id: "chunk-uuid-001",                                      │
│    text: "GreenLife Mart là chuỗi cửa hàng...",              │
│    vector: [0.234, -0.456, 0.123, ..., 0.789],              │
│    metadata: {                                                │
│      document_id: "doc-uuid-001",                             │
│      position: 0,                                             │
│      chunk_size: 890,                                         │
│      created_at: "2024-12-28 10:30:01"                        │
│    }                                                          │
│  }                                                            │
│                                                               │
│  Row 2:                                                       │
│  {                                                            │
│    id: "chunk-uuid-002",                                      │
│    text: "...đáp ứng nhu cầu tiêu dùng nhanh...",            │
│    vector: [0.145, -0.234, 0.567, ..., 0.456],              │
│    metadata: {                                                │
│      document_id: "doc-uuid-001",                             │
│      position: 1,                                             │
│      chunk_size: 750,                                         │
│      created_at: "2024-12-28 10:30:01"                        │
│    }                                                          │
│  }                                                            │
└───────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────┐
│  Collection: Entity_name                                      │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  Row 1:                                                       │
│  {                                                            │
│    id: "ent-uuid-001",                                        │
│    name: "GreenLife Mart",                                    │
│    vector: [0.234, -0.456, 0.123, ..., 0.789],              │
│    metadata: {                                                │
│      entity_id: "ent-uuid-001",                               │
│      entity_type: "Organization",                             │
│      source_chunk_id: "chunk-uuid-001",                       │
│      confidence: 0.98                                         │
│    }                                                          │
│  }                                                            │
│                                                               │
│  Row 2:                                                       │
│  {                                                            │
│    id: "ent-uuid-002",                                        │
│    name: "Sống xanh - Mua sắm xanh",                         │
│    vector: [0.567, 0.123, 0.890, ..., 0.234],              │
│    metadata: {                                                │
│      entity_id: "ent-uuid-002",                               │
│      entity_type: "Concept",                                  │
│      source_chunk_id: "chunk-uuid-001",                       │
│      confidence: 0.95                                         │
│    }                                                          │
│  }                                                            │
│                                                               │
│  Row 3-8: (6 more entities)                                   │
│                                                               │
└───────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────┐
│  Collection: Entity_description                               │
├───────────────────────────────────────────────────────────────┤
│                                                               │
│  Row 1:                                                       │
│  {                                                            │
│    id: "ent-uuid-001_desc",                                   │
│    description: "Chuỗi cửa hàng tiện lợi theo định hướng...", │
│    vector: [0.145, -0.234, 0.567, ..., 0.456],              │
│    metadata: {                                                │
│      entity_id: "ent-uuid-001",                               │
│      entity_name: "GreenLife Mart",                           │
│      source_chunk_id: "chunk-uuid-001",                       │
│      confidence: 0.98                                         │
│    }                                                          │
│  }                                                            │
│                                                               │
│  Row 2-8: (7 more descriptions)                               │
│                                                               │
└───────────────────────────────────────────────────────────────┘
```

### Step 3.4: Summary

```
PHASE 3 RESULT:
═══════════════════════════════════════════════════════════════

VECTOR STORE (LanceDB):
✅ Collection: DocumentChunk_text
   - 2 rows (chunks)

✅ Collection: Entity_name
   - 8 rows (entity names)

✅ Collection: Entity_description
   - 8 rows (entity descriptions)

✅ Total indexed: 18 vectors (all 768-dimensional)

Status: Ready for semantic search
```

---

## 📊 FINAL STATE: Complete Data Storage

```
┌─────────────────────────────────────────────────────────────────┐
│                    ALL 3 STORES - FINAL STATE                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  1️⃣ RELATIONAL STORE (SQLite - ./cognee.db)                    │
│  ├─ documents table:                                            │
│  │  └─ doc-uuid-001 {source, created_at, status}              │
│  │                                                              │
│  ├─ document_chunks table:                                      │
│  │  ├─ chunk-uuid-001 {document_id, position, text}           │
│  │  └─ chunk-uuid-002 {document_id, position, text}           │
│  │                                                              │
│  ├─ entities table:                                             │
│  │  ├─ ent-uuid-001: GreenLife Mart (Organization)            │
│  │  ├─ ent-uuid-002: Sống xanh... (Concept)                   │
│  │  ├─ ent-uuid-003: Thân thiện... (Attribute)                │
│  │  ├─ ent-uuid-004: Hà Nội (Location)                        │
│  │  ├─ ent-uuid-005: Đà Nẵng (Location)                       │
│  │  ├─ ent-uuid-006: TP.HCM (Location)                        │
│  │  ├─ ent-uuid-007: 120 (Metric)                             │
│  │  └─ ent-uuid-008: 2016 (Date)                              │
│  │                                                              │
│  └─ relationships table:                                        │
│     ├─ rel-uuid-001: GreenLife → Sống xanh (follows_directive) │
│     ├─ rel-uuid-002: GreenLife → Thân thiện (attribute)        │
│     ├─ rel-uuid-003: GreenLife → Hà Nội (has_branch_in)       │
│     ├─ rel-uuid-004: GreenLife → Đà Nẵng (has_branch_in)      │
│     ├─ rel-uuid-005: GreenLife → TP.HCM (has_branch_in)       │
│     ├─ rel-uuid-006: GreenLife → 120 (has_branch_count)       │
│     └─ rel-uuid-007: GreenLife → 2016 (founded_in)            │
│                                                                 │
│  ────────────────────────────────────────────────────────────  │
│                                                                 │
│  2️⃣ VECTOR STORE (LanceDB - ./lancedb/)                        │
│  ├─ DocumentChunk_text:                                        │
│  │  ├─ Row 1: chunk-uuid-001 + [0.234, ...] + metadata        │
│  │  └─ Row 2: chunk-uuid-002 + [0.145, ...] + metadata        │
│  │                                                              │
│  ├─ Entity_name:                                               │
│  │  ├─ Row 1: ent-uuid-001 + [0.234, ...] + metadata          │
│  │  ├─ Row 2: ent-uuid-002 + [0.567, ...] + metadata          │
│  │  ├─ Row 3: ent-uuid-003 + [0.123, ...] + metadata          │
│  │  ├─ Row 4: ent-uuid-004 + [0.456, ...] + metadata          │
│  │  ├─ Row 5: ent-uuid-005 + [0.789, ...] + metadata          │
│  │  ├─ Row 6: ent-uuid-006 + [0.234, ...] + metadata          │
│  │  ├─ Row 7: ent-uuid-007 + [0.567, ...] + metadata          │
│  │  └─ Row 8: ent-uuid-008 + [0.123, ...] + metadata          │
│  │                                                              │
│  └─ Entity_description:                                        │
│     ├─ Row 1: ent-uuid-001_desc + [0.145, ...] + metadata     │
│     ├─ Row 2: ent-uuid-002_desc + [0.456, ...] + metadata     │
│     ├─ Row 3-8: (6 more entity descriptions)                   │
│                                                                 │
│  ────────────────────────────────────────────────────────────  │
│                                                                 │
│  3️⃣ GRAPH STORE (Kuzu - embedded)                              │
│  ├─ Nodes: 8 Entity nodes                                      │
│  │  └─ Each: {id, name, type, properties}                      │
│  │                                                              │
│  └─ Edges: 7 Relationship edges                                │
│     ├─ GreenLife -[follows_directive]→ Sống xanh               │
│     ├─ GreenLife -[provides_with_attr]→ Thân thiện             │
│     ├─ GreenLife -[has_branch_in]→ Hà Nội                      │
│     ├─ GreenLife -[has_branch_in]→ Đà Nẵng                     │
│     ├─ GreenLife -[has_branch_in]→ TP.HCM                      │
│     ├─ GreenLife -[has_branch_count]→ 120                      │
│     └─ GreenLife -[founded_in]→ 2016                           │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔗 Inter-Store Linking: Chi Tiết Kết Nối

### Link 1: Document → Chunks (SQL)

```
documents table:
├─ doc-uuid-001

     ↓ (FK: document_id)

document_chunks table:
├─ chunk-uuid-001 {document_id: "doc-uuid-001", ...}
└─ chunk-uuid-002 {document_id: "doc-uuid-001", ...}

Link Type: Foreign Key (SQL)
```

### Link 2: Chunks → Vector (Metadata)

```
document_chunks table:
├─ chunk-uuid-001 {text: "GreenLife Mart...", ...}

     ↓ (Same ID + Embedding)

DocumentChunk_text (Vector):
└─ Row {
    id: "chunk-uuid-001",
    text: "GreenLife Mart...",
    vector: [0.234, ...],
    metadata: {document_id: "doc-uuid-001"}
   }

Link Type: Shared ID + Metadata reference
```

### Link 3: Entities → Vector (Metadata)

```
entities table:
├─ ent-uuid-001 {name: "GreenLife Mart", ...}

     ↓ (Same ID + Embedding)

Entity_name (Vector):
└─ Row {
    id: "ent-uuid-001",
    name: "GreenLife Mart",
    vector: [0.234, ...],
    metadata: {entity_id: "ent-uuid-001"}
   }

Entity_description (Vector):
└─ Row {
    id: "ent-uuid-001_desc",
    description: "Chuỗi cửa hàng...",
    vector: [0.145, ...],
    metadata: {entity_id: "ent-uuid-001"}
   }

Link Type: Shared ID + Multiple collections per entity
```

### Link 4: Entities → Graph (Nodes)

```
entities table:
├─ ent-uuid-001 {name: "GreenLife Mart", type: "Organization"}

     ↓ (Same ID as Graph node)

Kuzu Graph:
└─ Node {id: "ent-uuid-001", name: "GreenLife Mart", ...}

Link Type: Shared ID for node creation
```

### Link 5: Relationships → Graph (Edges)

```
relationships table:
├─ rel-uuid-001 {
    source_id: "ent-uuid-001",
    target_id: "ent-uuid-002",
    relation_type: "follows_directive"
   }

     ↓ (Create edge with referenced IDs)

Kuzu Graph:
└─ Edge {
    source: ent-uuid-001,
    relation: "follows_directive",
    target: ent-uuid-002
   }

Link Type: FK references → Edge creation
```

---

## 🚀 Complete Query Flow Example

### Query: "GreenLife Mart ở đâu?"

```
USER QUERY: "GreenLife Mart ở đâu?"

STEP 1: Vector Search
────────────────────────────────────
Query embedding: "GreenLife Mart ở đâu?" → [q1, q2, ..., q768]

Search Entity_name collection:
├─ Result 1: ent-uuid-001 (GreenLife Mart) - Score 0.98
├─ Result 2: ent-uuid-002 (Sống xanh) - Score 0.45

Search Entity_description collection:
├─ Result 1: ent-uuid-001_desc - Score 0.92

Search DocumentChunk_text collection:
├─ Result 1: chunk-uuid-001 (contains "Hà Nội, Đà Nẵng, TP.HCM") - Score 0.87


STEP 2: Lookup in Relational
────────────────────────────────────
SELECT * FROM entities WHERE id = 'ent-uuid-001'
→ {name: "GreenLife Mart", type: "Organization", confidence: 0.98}

SELECT * FROM document_chunks WHERE id = 'chunk-uuid-001'
→ {text: "...Hà Nội, Đà Nẵng, TP.HCM", document_id: "doc-uuid-001"}


STEP 3: Graph Traversal
────────────────────────────────────
MATCH (org:Entity)-[r:has_branch_in]->(loc:Entity)
WHERE org.id = 'ent-uuid-001'
RETURN loc

Results:
├─ ent-uuid-004: Hà Nội
├─ ent-uuid-005: Đà Nẵng
└─ ent-uuid-006: TP.HCM


STEP 4: Enrich Results
────────────────────────────────────
SELECT * FROM entities WHERE id IN ('ent-uuid-004', 'ent-uuid-005', 'ent-uuid-006')
→ Complete location details


STEP 5: Final Answer
────────────────────────────────────
GreenLife Mart có chi nhánh ở:
├─ Hà Nội (from graph relationship)
├─ Đà Nẵng (from graph relationship)
└─ TP.HCM (from graph relationship)

Evidence: Vector search found relevant chunks, graph shows locations
Score: High confidence (0.95+)
```

---

## 📈 Data Transformation Summary

```
┌──────────────────────────────────────────────────────────────────┐
│           RAW TEXT → FINAL STRUCTURED DATA                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  RAW INPUT:                                                      │
│  "GreenLife Mart là chuỗi cửa hàng..."                           │
│  (1 document, 2 sentences, 450 words)                            │
│                                                                  │
│         ⬇️ PHASE 1: CHUNKING                                    │
│                                                                  │
│  2 Document Chunks                                               │
│  ├─ chunk-uuid-001 (890 chars)                                   │
│  └─ chunk-uuid-002 (750 chars)                                   │
│                                                                  │
│         ⬇️ PHASE 2: EXTRACTION                                  │
│                                                                  │
│  8 Entities                                                      │
│  ├─ 1 Organization                                               │
│  ├─ 1 Concept                                                    │
│  ├─ 1 Attribute                                                  │
│  ├─ 3 Locations                                                  │
│  ├─ 1 Metric                                                     │
│  └─ 1 Date                                                       │
│                                                                  │
│  7 Relationships                                                 │
│  ├─ 1 follows_directive                                          │
│  ├─ 1 provides_products_with_attribute                           │
│  ├─ 3 has_branch_in                                              │
│  ├─ 1 has_branch_count                                           │
│  └─ 1 founded_in                                                 │
│                                                                  │
│         ⬇️ PHASE 3: EMBEDDING                                   │
│                                                                  │
│  18 Vectors (768-dimensional each)                               │
│  ├─ 2 Document chunk vectors                                     │
│  ├─ 8 Entity name vectors                                        │
│  └─ 8 Entity description vectors                                 │
│                                                                  │
│  ═════════════════════════════════════════════════════════════   │
│                                                                  │
│  STORED IN 3 DATABASES:                                          │
│                                                                  │
│  ✅ SQLite (Metadata):                                           │
│     - 1 document record                                          │
│     - 2 chunk records                                            │
│     - 8 entity records                                           │
│     - 7 relationship records                                     │
│                                                                  │
│  ✅ LanceDB (Vectors):                                           │
│     - 18 vector rows across 3 collections                        │
│                                                                  │
│  ✅ Kuzu (Graph):                                                │
│     - 8 entity nodes                                             │
│     - 7 relationship edges                                       │
│                                                                  │
│  ═════════════════════════════════════════════════════════════   │
│                                                                  │
│  ALL LINKED BY SHARED IDs                                        │
│  ├─ doc-uuid-001 (document)                                      │
│  ├─ chunk-uuid-001, chunk-uuid-002 (chunks)                      │
│  └─ ent-uuid-001 to ent-uuid-008 (entities)                      │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 💡 Key Concepts

### 1. IDs as Universal Bridges

```
Mỗi entity/chunk có ID duy nhất (UUID)
→ ID tồn tại ở cả 3 stores
→ Có thể jump giữa stores dùng ID

Example:
ent-uuid-001 tồn tại ở:
  - SQLite: entities table
  - LanceDB: Entity_name & Entity_description collections
  - Kuzu: Node (ent-uuid-001)

→ Search result từ 1 store → Lookup ở stores khác dùng same ID
```

### 2. Metadata as Context Bridge

```
Vector rows chứa metadata:
{
  id: "chunk-uuid-001",
  vector: [...],
  metadata: {
    document_id: "doc-uuid-001",    ← Link to SQL
    position: 0,
    entity_ids: ["ent-001", "ent-002"],  ← Link to graph
  }
}

→ Vector search result → metadata → Lookup in other stores
```

### 3. Collections as Field-Level Indexing

```
1 Entity type → Multiple collections (1 per index_field)

Entity:
├─ name field → Entity_name collection
├─ description field → Entity_description collection

→ Separate search spaces for different fields
→ Better relevance ranking
```

### 4. Graph as Relationship Schema

```
Relationships only exist in Graph + SQL

Vector: Search by similarity
SQL: Store structure & metadata
Graph: Show connections

→ Complete picture: similarity + relationships + context
```
