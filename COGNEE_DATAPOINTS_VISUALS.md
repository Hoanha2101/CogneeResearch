# Cognee DataPoints - Visual Architecture & Diagrams

Complete visual reference for understanding Cognee's DataPoint architecture.

---

## 📊 Complete Class Hierarchy

```
DataPoint (Base Class)
│
├─ Infrastructure Layer
│  ├─ DataPoint (core)
│  ├─ ExtendableDataPoint (for extensions)
│  └─ Edge (for relationships)
│
├─ Knowledge Graph Layer
│  ├─ Entity
│  ├─ EntityType
│  ├─ Event
│  ├─ Timestamp (for events)
│  ├─ Interval (for events)
│  ├─ Triplet (relationships)
│  └─ NodeSet (collections)
│
├─ Document Processing Layer
│  ├─ Document (base)
│  ├─ TextDocument
│  ├─ PdfDocument
│  ├─ AudioDocument
│  ├─ DocumentChunk (critical)
│  ├─ TextSummary
│  └─ CodeSummary
│
├─ Code Analysis Layer
│  ├─ Repository
│  ├─ CodeFile
│  ├─ FunctionDefinition
│  ├─ ClassDefinition
│  ├─ ImportStatement
│  └─ CodePart
│
├─ Web & Data Layer
│  ├─ WebPage
│  ├─ WebSite
│  ├─ ScrapingJob
│  ├─ DatabaseSchema
│  ├─ SchemaTable
│  └─ SchemaRelationship
│
└─ Specialized Layer
   ├─ FeedbackEnrichment
   ├─ GraphitiNode
   ├─ Rule
   └─ RuleSet
```

---

## 🔄 Data Flow Diagrams

### Flow 1: Document Processing Pipeline

```
┌─────────────────────────────────────────────────────┐
│          USER INPUT: Document                        │
│  (Text, PDF, Audio, or raw text string)             │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│     CREATE: Document DataPoint Instance             │
│  ┌─────────────────────────────────────────────┐   │
│  │ TextDocument(                               │   │
│  │   name="article.txt",                       │   │
│  │   raw_data_location="/path/to/file.txt"    │   │
│  │ )                                           │   │
│  └─────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│   ADD TO COGNEE: cognee.add(data=doc, ...)         │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│       CHUNKING: Document split into segments       │
│    ┌───────────────────────────────────────────┐   │
│    │ Chunk 1 (0-512 tokens) ──────────────┐   │   │
│    │ Chunk 2 (512-1024 tokens) ────────┐  │   │   │
│    │ Chunk 3 (1024-1536 tokens) ──────┐ │  │   │   │
│    │ ...                                │ │  │   │   │
│    └────────────────────────────────────┘ │  │   │   │
│    Creates DocumentChunk DataPoints ◄─────┘  │   │   │
│    (with text, chunk_size, chunk_index)       │   │
│  ┌───────────────────────────────────────┐   │   │
│  │ DocumentChunk(                        │   │   │
│  │   text="Machine learning is...",      │   │   │
│  │   chunk_size=128,                     │   │   │
│  │   chunk_index=0,                      │   │   │
│  │   cut_type="paragraph",               │   │   │
│  │   is_part_of=document                 │   │   │
│  │ )                                     │   │   │
│  └───────────────────────────────────────┘   │   │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│  COGNIFY: cognee.cognify(datasets=[...])           │
│  ┌─────────────────────────────────────────────┐   │
│  │ Process DocumentChunks with LLM             │   │
│  │ Extract Entities, Relationships, Events     │   │
│  └─────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│   CREATE: Derived DataPoints                        │
│  ┌─────────────────────────────────────────────┐   │
│  │ Entity(name="Albert Einstein", ...)         │   │
│  │ Entity(name="Physics", ...)                 │   │
│  │ Triplet(text="Einstein developed...", ...) │   │
│  │ TextSummary(text="Summary of chunk...", ...)│   │
│  └─────────────────────────────────────────────┘   │
└────────────────────┬────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────┐
│   STORE: add_data_points([entities, triplets, ...])│
└────────────────────┬────────────────────────────────┘
                     │
           ┌─────────┴─────────┐
           │                   │
           ▼                   ▼
    ┌──────────────┐    ┌──────────────┐
    │  Vector DB   │    │  Graph DB    │
    ├──────────────┤    ├──────────────┤
    │DocumentChunk │    │   Nodes      │
    │_text         │    │ (Entities)   │
    │              │    │              │
    │Entity_name   │    │   Edges      │
    │              │    │ (Relations)  │
    │Triplet_text  │    │              │
    └──────────────┘    └──────────────┘
           │                   │
           ▼                   ▼
    ┌──────────────┐    ┌──────────────┐
    │  Search:     │    │  Graph Query:│
    │"machine      │    │  Find paths, │
    │ learning"    │    │  traverse    │
    └──────────────┘    └──────────────┘
```

---

### Flow 2: Entity Creation & Knowledge Graph Building

```
STEP 1: Define Entity Types
┌──────────────────────────────────────┐
│ EntityType(                          │
│   name="Person",                     │
│   description="A human individual"   │
│ )                                    │
└──────────────────┬───────────────────┘
                   │
STEP 2: Create Entities
┌──────────────────────────────────────┐
│ Entity(                              │
│   name="Albert Einstein",            │
│   is_a=person_type,                  │
│   description="Physicist"            │
│ )                                    │
└──────────────────┬───────────────────┘
                   │
STEP 3: Create Relationships
┌──────────────────────────────────────┐
│ Triplet(                             │
│   text="Einstein worked at Princeton" │
│   from_node_id="einstein_id",        │
│   to_node_id="princeton_id"          │
│ )                                    │
└──────────────────┬───────────────────┘
                   │
STEP 4: Store All
┌──────────────────────────────────────┐
│ await add_data_points([              │
│   person_type,                       │
│   einstein,                          │
│   princeton,                         │
│   triplet                            │
│ ])                                   │
└──────────────────┬───────────────────┘
                   │
STEP 5: Knowledge Graph
┌────────────────────────────────────────┐
│         Knowledge Graph                │
│                                        │
│     Person (Entity Type)               │
│        ▲                               │
│        │ is_a                          │
│        │                               │
│   Albert Einstein ──worked_at──► Princeton
│     (Entity)                 (Triplet)  (Entity)
│                                        │
└────────────────────────────────────────┘
```

---

## 📁 File Organization Diagram

```
cognee/
│
├── infrastructure/engine/models/
│   │
│   ├─ DataPoint.py
│   │  └─ Base class for all DataPoints
│   │     (Universal fields: id, created_at, metadata, type)
│   │
│   ├─ ExtendableDataPoint.py
│   │  └─ Extension point for custom DataPoints
│   │
│   └─ Edge.py
│      └─ Relationship metadata (weight, properties)
│
├── modules/
│   │
│   ├─ chunking/models/
│   │  └─ DocumentChunk.py ⭐ CRITICAL
│   │     └─ Chunk of text with metadata
│   │        (index_fields: ["text"])
│   │
│   ├─ engine/models/
│   │  ├─ Entity.py ⭐
│   │  ├─ EntityType.py
│   │  ├─ Event.py ⭐
│   │  ├─ Timestamp.py
│   │  ├─ Interval.py
│   │  ├─ Triplet.py
│   │  └─ node_set.py
│   │
│   └─ data/processing/document_types/
│      ├─ Document.py (base)
│      ├─ TextDocument.py
│      ├─ PdfDocument.py
│      └─ AudioDocument.py
│
├── shared/
│   └─ CodeGraphEntities.py
│      ├─ Repository
│      ├─ CodeFile ⭐
│      ├─ FunctionDefinition
│      ├─ ClassDefinition
│      ├─ ImportStatement
│      └─ CodePart
│
└── tasks/
   │
   ├─ summarization/
   │  └─ models.py
   │     ├─ TextSummary
   │     └─ CodeSummary
   │
   ├─ web_scraper/
   │  └─ models.py
   │     ├─ WebPage
   │     ├─ WebSite
   │     └─ ScrapingJob
   │
   ├─ schema/
   │  └─ models.py
   │     ├─ DatabaseSchema
   │     ├─ SchemaTable
   │     └─ SchemaRelationship
   │
   ├─ feedback/
   │  └─ models.py
   │     └─ FeedbackEnrichment
   │
   ├─ temporal_awareness/
   │  └─ graphiti_model.py
   │     └─ GraphitiNode
   │
   └─ codingagents/
      └─ coding_rule_associations.py
         ├─ Rule
         └─ RuleSet

⭐ = Most commonly used classes
```

---

## 🗂️ Collection Creation Flowchart

```
DataPoint Class Definition
│
├─ metadata = {
│  │  "index_fields": ["field1", "field2"]
│  └─ }
│
└─ For EACH field in index_fields:
   │
   ├─ Create collection: "{ClassName}_{FieldName}"
   │
   ├─ Vector DB stores embeddings
   │
   └─ Enable semantic search on that field

EXAMPLE:

DocumentChunk class:
├─ text: str ◄─── in index_fields
├─ chunk_size: int
├─ chunk_index: int
├─ cut_type: str
├─ is_part_of: Document
└─ metadata = {"index_fields": ["text"]}

Result:
└─ Collections Created: DocumentChunk_text
   (stores embeddings of text field)
   (chunk_size, chunk_index NOT indexed)

WebPage class:
├─ name: str ◄─── in index_fields
├─ content: str ◄─── in index_fields
├─ description: str ◄─── in index_fields
├─ status_code: int
└─ metadata = {
   "index_fields": ["name", "description", "content"]
}

Result:
└─ Collections Created:
   ├─ WebPage_name
   ├─ WebPage_description
   └─ WebPage_content
   (3 separate vector collections)
```

---

## 🔍 Search & Retrieval Process

```
USER QUERY
│
└─ "Find documents about machine learning"
   │
   ▼
COGNEE SEARCH API
│
├─ cognee.search(
│  │  query_text="machine learning",
│  │  top_k=5
│  └─ )
│
▼
VECTOR EMBEDDING
│
├─ Convert query to embedding
├─ Search in collections:
│  │  • DocumentChunk_text
│  │  • Entity_name
│  │  • WebPage_content
│  │  • etc.
│  └─
│
▼
VECTOR DB LOOKUP
│
├─ Find most similar embeddings
├─ Return top_k results (5)
└─
│
▼
RESULTS
│
├─ DocumentChunk(id=..., text="...", similarity=0.92)
├─ DocumentChunk(id=..., text="...", similarity=0.88)
├─ Entity(id=..., name="...", similarity=0.85)
├─ WebPage(id=..., content="...", similarity=0.82)
└─ TextSummary(id=..., text="...", similarity=0.78)
```

---

## 🎯 Class Relationships Diagram

```
┌─────────────────────────────────────────────────────┐
│                  DataPoint (Base)                    │
│  id, created_at, updated_at, metadata, type, etc.  │
└────────────────────┬────────────────────────────────┘
                     │
         ┌───────────┼───────────┐
         │           │           │
         ▼           ▼           ▼
    ┌────────┐  ┌────────┐  ┌──────────┐
    │Document│  │ Entity │  │  Event   │
    └───┬────┘  └───┬────┘  └────┬─────┘
        │           │             │
        ├─►TextDoc  ├─►EntityType │
        │           │             ├─►Timestamp
        ├─►PdfDoc   │             │
        │           └─►is_a───┐   ├─►Interval
        ├─►AudioDoc          │   │
        │                    │   │
        └─►DocumentChunk ────┼───┘
           (contains[]) ◄────┘

Relationships:
┌─────────────────────────────────┐
│           Triplet               │
│  text: "Entity1 → Entity2"      │
│  from_node_id: Entity.id        │
│  to_node_id: Entity.id          │
└─────────────────────────────────┘

Collections:
┌─────────────────────────────────┐
│          NodeSet                │
│  name: "Group of related nodes" │
│  contains: [Entity, Event, ...] │
└─────────────────────────────────┘
```

---

## 💾 Storage Architecture

```
┌─────────────────────────────────────────────────────┐
│         APPLICATION LAYER                           │
│  (Your code using Cognee API)                       │
└────────────────────┬────────────────────────────────┘
                     │
┌─────────────────────┴─────────────────────┐
│       COGNEE LAYER                        │
│  (DataPoints, Tasks, Pipelines)           │
└─────────────────────┬─────────────────────┘
                      │
         ┌────────────┼────────────┐
         │            │            │
         ▼            ▼            ▼
    ┌──────────┐ ┌──────────┐ ┌────────┐
    │VECTOR DB │ │GRAPH DB  │ │METADATA│
    │(LanceDB) │ │(Neo4j/   │ │STORAGE │
    │          │ │ Kuzu)    │ │        │
    ├──────────┤ ├──────────┤ ├────────┤
    │Collections│ │Nodes &   │ │Version,│
    │(embeddings)│ │Edges     │ │Indexes,│
    │          │ │(Relations)│ │Props   │
    │Names:    │ │          │ │        │
    │DClass_   │ │Patterns: │ │        │
    │FieldName │ │(Entity)  │ │        │
    │          │ │--[rel]-->│ │        │
    │          │ │(Entity)  │ │        │
    └──────────┘ └──────────┘ └────────┘
         │            │            │
         └────────────┼────────────┘
                      │
         ┌────────────┴────────────┐
         │                         │
         ▼                         ▼
    ┌──────────────┐         ┌──────────────┐
    │SEMANTIC SEARCH│         │GRAPH QUERIES │
    │on text fields│         │Relationships │
    └──────────────┘         └──────────────┘
```

---

## 📊 Index Field Impact

```
Few Index Fields:        Many Index Fields:
┌──────────────────┐    ┌──────────────────┐
│ DocumentChunk    │    │ WebPage          │
│ index_fields:    │    │ index_fields:    │
│ ["text"]         │    │ ["name",         │
│                  │    │  "description",  │
│ Collections:     │    │  "content"]      │
│ 1 (text only)    │    │                  │
│                  │    │ Collections:     │
│ Storage: 128 MB  │    │ 3 (each field)   │
│ Search Speed:++  │    │                  │
│ Search Recall:~~ │    │ Storage: 384 MB  │
│                  │    │ Search Speed:~   │
│                  │    │ Search Recall:+++│
└──────────────────┘    └──────────────────┘
```

---

## 🔄 Metadata Lifecycle

```
DataPoint Creation
│
├─ id: generated (uuid4)
├─ created_at: set to now
├─ updated_at: set to now
├─ type: set to class name
├─ version: set to 1
│
▼
Storage
│
├─ Vector DB: index_fields only
├─ Graph DB: full DataPoint
├─ Metadata DB: version info
│
▼
Updates
│
├─ updated_at: refreshed
├─ version: incremented
├─ ontology_valid: marked
│
▼
Querying
│
├─ Search via vectors (index_fields)
├─ Query via graph (relationships)
├─ Filter by metadata (type, created_at)
│
▼
Retrieval
│
└─ Return DataPoint + metadata
```

---

## ⚡ Performance Considerations

```
INDEXING DECISION TREE

Do I need semantic search on this field?
│
├─ YES → Add to index_fields
│  │     ├─ Creates vector collection
│  │     ├─ Slower ingestion
│  │     ├─ More storage
│  │     ├─ Faster search
│  │     └─ Better relevance
│  │
└─ NO → Keep as property only
       ├─ No collection
       ├─ Faster ingestion
       ├─ Less storage
       ├─ Manual filtering needed
       └─ Must include in property filters

EXAMPLE:
Document metadata:
├─ name: "article.txt" ───► INDEX (users search by filename)
├─ created_at: timestamp ──► NO INDEX (filter by date range)
├─ content: full text ─────► INDEX (core search)
└─ file_hash: uuid ────────► NO INDEX (internal use)
```

---

## 🎯 Decision Matrix: Which DataPoint to Use

```
My Data:                   Use DataPoint:
─────────────────────────────────────────────
Text document              Document + DocumentChunk
PDF document               PdfDocument + DocumentChunk
Audio recording            AudioDocument + DocumentChunk
Named entity               Entity + EntityType
Relationship between       Triplet
  two entities
Point in time              Event + Timestamp
Time range                 Event + Interval
Code file                  CodeFile + FunctionDefinition
Scraped web page           WebPage
Database table             SchemaTable
Summary of text            TextSummary
User feedback              FeedbackEnrichment
Coding rule                Rule + RuleSet
Repository                 Repository + CodeFile
Temporal data              GraphitiNode
```

---

## 🔗 Common Integration Patterns

```
Pattern 1: Process → Extract → Store
┌──────────┐    ┌──────────┐    ┌──────────┐
│Document  │───►│Extract   │───►│Store in  │
│          │    │Entities  │    │Graph     │
└──────────┘    └──────────┘    └──────────┘

Pattern 2: Enrich → Validate → Update
┌──────────┐    ┌──────────┐    ┌──────────┐
│Entity    │───►│Add       │───►│Update    │
│          │    │Feedback  │    │Graph     │
└──────────┘    └──────────┘    └──────────┘

Pattern 3: Chunk → Summarize → Store
┌──────────┐    ┌──────────┐    ┌──────────┐
│Chunks    │───►│Generate  │───►│Add       │
│          │    │Summary   │    │DataPoints│
└──────────┘    └──────────┘    └──────────┘

Pattern 4: Query → Retrieve → Present
┌──────────┐    ┌──────────┐    ┌──────────┐
│Search    │───►│Vector DB │───►│Present   │
│Query     │    │lookup    │    │Results   │
└──────────┘    └──────────┘    └──────────┘
```

---

## 📈 Scale Considerations

```
Small Project (< 1000 chunks):
├─ Few DataPoint types (5-10)
├─ 1-5 collections
├─ Simple relationships
└─ Single Vector DB sufficient

Medium Project (1000-100k chunks):
├─ Multiple DataPoint types (15-20)
├─ 20-50 collections
├─ Complex relationships
├─ Dedicated Vector DB
└─ Graph DB optimization needed

Large Project (100k+ chunks):
├─ Many DataPoint types (25+)
├─ 100+ collections
├─ Rich relationships
├─ Distributed Vector DB
├─ Sharded Graph DB
├─ Caching layer needed
└─ Custom indexing strategies
```

---

This visual guide complements the other documentation.  
For details, see: [COGNEE_BUILTIN_DATAPOINTS.md](COGNEE_BUILTIN_DATAPOINTS.md)
