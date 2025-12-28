# 🏗️ COGNEE DEEP ARCHITECTURE - CHI TIẾT TỪ A ĐẾN Z

## 📑 MỤC LỤC

1. [Toàn Cảnh Kiến Trúc](#toàn-cảnh-kiến-trúc)
2. [DataPoints - Nguyên Tử Tri Thức](#datapoints---nguyên-tử-tri-thức)
3. [Tasks - Đơn Vị Xử Lý](#tasks---đơn-vị-xử-lý)
4. [Pipelines - Luồng Xử Lý](#pipelines---luồng-xử-lý)
5. [Từng Bước Xử Lí Dữ Liệu](#từng-bước-xử-lí-dữ-liệu)
6. [Lưu Trữ: Vector DB & Graph DB](#lưu-trữ-vector-db--graph-db)
7. [Tìm Kiếm & Truy Vấn](#tìm-kiếm--truy-vấn)
8. [User & Dataset Management](#user--dataset-management)
9. [Sessions & Caching](#sessions--caching)
10. [Code Examples Thực Tế](#code-examples-thực-tế)

---

## 🏛️ Toàn Cảnh Kiến Trúc

### 3 Lớp Lưu Trữ Chính

```
┌─────────────────────────────────────────────────────────┐
│               USER APPLICATION LAYER                     │
│  (Your code: add(), cognify(), search())                 │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│            API LAYER (High-level Operations)            │
│  • ADD    → Ingest & prepare data                       │
│  • COGNIFY → Build knowledge graph                      │
│  • SEARCH → Query & retrieve                            │
└────────────────────────┬────────────────────────────────┘
                         │
┌────────────────────────▼────────────────────────────────┐
│          PIPELINE EXECUTION LAYER                        │
│  • Task orchestration                                    │
│  • User authorization                                    │
│  • Dataset management                                    │
│  • Batch processing                                      │
└────────────────────────┬────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                 ▼
    ┌─────────┐      ┌────────┐       ┌─────────┐
    │RELATIONAL    │VECTOR   │       │ GRAPH   │
    │  DATABASE    │DATABASE │       │DATABASE │
    ├─────────┤    ├────────┤       ├─────────┤
    │Documents│    │Embeddings      │Entities │
    │Chunks   │    │Vectors │       │Relations│
    │Metadata │    │Indices │       │Triplets │
    │Users    │    │        │       │         │
    │Datasets │    │        │       │         │
    │Perms    │    │        │       │         │
    └─────────┘    └────────┘       └─────────┘
    (SQLite/       (LanceDB/        (Kuzu/
     PostgreSQL)    Chroma)          Neo4j)
```

### Mục Đích Mỗi Database

```
RELATIONAL DATABASE
├─ Document-level metadata & provenance
├─ User authentication & roles
├─ Dataset definitions & ownership
├─ Access control lists (ACL)
├─ Pipeline run tracking
└─ Chunk metadata

VECTOR DATABASE
├─ Semantic embeddings of chunks
├─ Semantic embeddings of entities
├─ Field-level indexing (for semantic search)
├─ Similarity indices
└─ Fast retrieval by semantic meaning

GRAPH DATABASE
├─ Entities (nodes) extracted from text
├─ Relationships (edges) between entities
├─ Entity properties & attributes
├─ Triplet relationships
└─ Graph traversal queries (Cypher)
```

---

## 💎 DataPoints - Nguyên Tử Tri Thức

### Khái Niệm

**DataPoint** = Pydantic model đơn vị biểu diễn **một concept/thông tin**

```python
from pydantic import BaseModel
from typing import List
from uuid import UUID, uuid4

# Định nghĩa DataPoint
class DataPoint(BaseModel):
    """Cơ sở cho tất cả data points"""
    id: UUID

    # Metadata cho indexing & search
    class Config:
        arbitrary_types_allowed = True
```

### Cấu Trúc DataPoint Chi Tiết

```python
# Example 1: Document Chunk (built-in)
class DocumentChunk(DataPoint):
    id: UUID                          # Unique identifier
    text: str                         # Actual content
    chunk_size: int                   # Size in tokens
    is_part_of: 'Document'            # Reference to parent
    chunk_index: int                  # Order in document
    cut_type: str                     # How it was split
    contains: List[str]               # Sub-chunks
    metadata: dict = {
        "index_fields": ["text"]      # THIS FIELD IS INDEXED (vectorized)
    }

# Example 2: Custom DataPoint
class Article(DataPoint):
    title: str
    content: str
    author: str
    publish_date: str
    category: str

    metadata: dict = {
        "index_fields": ["title", "content"]  # These get embedded & searchable
        # "author", "category" stay as properties only
    }

# Example 3: Entity (from graph)
class Entity(DataPoint):
    id: UUID
    type: str                         # "Person", "Place", "Organization"
    name: str
    description: str
    properties: dict                  # Additional attributes

    metadata: dict = {
        "index_fields": ["name", "description"]
    }
```

### Index Fields & Embeddings

```
┌─────────────────────────────────┐
│        DataPoint Instance       │
├─────────────────────────────────┤
│ id: UUID                        │  ─┐
│ text: "Machine learning..."     │   │
│ author: "John Doe"              │   │ metadata.index_fields = ["text"]
│ date: "2024-01-01"              │   │
│ metadata: {...}                 │  ─┘
└─────────────────────────────────┘
         │
         │ Processing
         ▼
    ┌─────────────────────────────────┐
    │   Embedding Generation          │
    ├─────────────────────────────────┤
    │ "text" field ONLY               │
    │ text → Vector (768 dimensions)  │
    │ Vector stored in Vector DB      │
    │ Search against this             │
    │                                 │
    │ author, date → Stored as        │
    │ metadata in relational DB       │
    │ Used for filtering, not search  │
    └─────────────────────────────────┘
```

### DataPoint → Graph Conversion

```python
# Tự động chuyển đổi
class KnowledgeGraph(DataPoint):
    """Represents entities & relationships"""
    entities: List[Entity]        # Nodes
    relationships: List[Relation] # Edges

# Khi add_data_points() được gọi:
# 1. DataPoint được phân tích
# 2. Entities (nodes) được trích xuất
# 3. Relationships (edges) được tìm ra
# 4. Tất cả được lưu vào Graph DB
```

**Trước & Sau:**

```
DataPoint (Atomic)
  ↓
(graph extraction)
  ↓
Graph (Nodes + Edges)

Example:
Input DataPoint (Text):
  "Albert Einstein worked at Princeton from 1933"

Output Graph:
  Node 1: (Person) Albert Einstein
  Node 2: (Organization) Princeton
  Node 3: (Date) 1933
  Edge 1: (Person) --worked_at--> (Organization)
  Edge 2: (Time) --dated--> 1933
```

---

## ⚙️ Tasks - Đơn Vị Xử Lý

### Khái Niệm Task

**Task** = Wrapper cho Python callable (function, coroutine, generator)

```python
from cognee.modules.pipelines.tasks.task import Task

# Task là abstraction layer cho:
# - Sync functions: def func()
# - Async functions: async def func()
# - Generators: def func() yield data
# - Async generators: async def func() yield data

class Task:
    executable: Callable        # The function/coroutine
    task_config: dict          # Configuration (batch size)
    default_params: dict       # Default arguments
    task_type: str             # "Coroutine", "Generator", etc

    def __init__(self, executable, *args, task_config=None, **kwargs):
        self.executable = executable
        self.default_params = {"args": args, "kwargs": kwargs}
        # Detects type automatically

    async def execute(self, args, next_batch_size=None):
        """Runs and yields results in batches"""
        async for result in self._execute_method(args):
            yield result
```

### Loại Tasks Dựa Trên Chức Năng

```
Input Processing Tasks
├─ resolve_data_directories()
│  └─ Find data files/directories
│
├─ ingest_data()
│  └─ Read & extract content from files
│
└─ classify_documents()
   └─ Determine document type

Content Processing Tasks
├─ extract_chunks_from_documents()
│  └─ Split documents into chunks
│
├─ extract_graph_from_data()
│  └─ Extract entities & relationships
│
└─ summarize_text()
   └─ Generate summaries

Persistence Tasks
├─ add_data_points()
│  └─ Store to databases
│
└─ index_data_points()
   └─ Index for searching

Access Control Tasks
└─ check_permissions_on_dataset()
   └─ Verify user has access
```

### Task Execution Flow

```python
# Creating a Task
task = Task(
    executable=my_function,
    arg1="value1",            # Default args
    task_config={
        "batch_size": 20      # Process 20 items per batch
    }
)

# Executing
async for batch_results in task.execute(input_data):
    # batch_results is a list of items from current batch
    print(f"Processed batch: {len(batch_results)} items")

# Behind the scenes:
# 1. my_function(arg1="value1", input_data)
# 2. Collects output in batches
# 3. Yields batch when full or end reached
# 4. Next task consumes these batches
```

### Task Dependencies (Chain Order)

```
Raw Data
  ↓
resolve_data_directories()
  ├─ Input: data paths/strings
  └─ Output: File objects/content

  ↓
ingest_data()
  ├─ Input: Files
  └─ Output: Document objects

  ↓
classify_documents()
  ├─ Input: Documents
  └─ Output: Classified documents

  ↓
extract_chunks_from_documents()
  ├─ Input: Documents
  └─ Output: DocumentChunk objects

  ↓
extract_graph_from_data()
  ├─ Input: Chunks
  └─ Output: KnowledgeGraph objects

  ↓
add_data_points()
  ├─ Input: DataPoint objects
  └─ Output: Saved in databases
```

---

## 🔄 Pipelines - Luồng Xử Lý

### Khái Niệm Pipeline

**Pipeline** = Sequence của Tasks được orchestrate

```python
from cognee.modules.pipelines import Task, run_pipeline

# Define tasks
tasks = [
    Task(task1_func, arg1="value"),
    Task(task2_func),
    Task(task3_func, task_config={"batch_size": 50})
]

# Run pipeline
async for run_info in run_pipeline(
    tasks=tasks,
    datasets=[dataset_id],
    data=input_data,
    user=user,
    pipeline_name="my_pipeline"
):
    print(f"Status: {run_info.status}")
    print(f"Progress: {run_info.progress}")
```

### Pipeline Execution Model

```
┌─────────────────────────────────────────┐
│   run_pipeline() Called                 │
├─────────────────────────────────────────┤
│ • Verifies user authorization           │
│ • Gets dataset information              │
│ • Creates pipeline run record           │
└────────────────┬────────────────────────┘
                 │
                 ▼
    ┌─────────────────────────────────────┐
    │  Layered Execution Model            │
    ├─────────────────────────────────────┤
    │ For each file in dataset:           │
    │   Task1.execute(file)               │
    │   Task2.execute(results_from_1)     │
    │   Task3.execute(results_from_2)     │
    │   ...                               │
    │                                     │
    │ Results flow as streams/batches     │
    └────────────────┬────────────────────┘
                     │
                     ▼
         ┌──────────────────────────┐
         │ Yield RunInfo updates    │
         │ • status                 │
         │ • progress               │
         │ • errors                 │
         │ • timestamps             │
         └──────────────────────────┘
```

### User Authorization in Pipeline

```python
# Inside run_pipeline:

1. User Check
   └─ If user is None → Get default user

2. Dataset Resolution
   ├─ resolve_authorized_user_datasets(
   │   datasets=dataset_names/ids,
   │   user=user
   │  )
   └─ Returns only datasets user can access

3. File-level Check
   └─ For each file:
       check_permissions_on_dataset()

4. Access Control
   └─ Only process files user has permission for
```

---

## 📥 Từng Bước Xử Lí Dữ Liệu (ADD Phase)

### Workflow: Raw Data → Stored Data

```
STEP 1: Data Resolution
─────────────────────────
Input: "path/to/file.pdf" or "raw text"

Tasks:
├─ resolve_data_directories()
│  └─ Identify data type & location
│
├─ Check file exists
│  └─ Validate accessibility
│
└─ Output: FileInfo objects

STEP 2: Content Extraction
──────────────────────────
Input: File paths

Extraction Methods:
├─ PDF → pytesseract/ocr
├─ Images → vision model
├─ Audio → speech-to-text
├─ Code → ast parsing
├─ HTML → BeautifulSoup
├─ Text → direct read
└─ URLs → web scraping

Task: ingest_data()
Output: Document objects with:
  {
    id: UUID,
    content: str,
    file_path: str,
    file_type: str,
    extracted_at: datetime
  }

STEP 3: Dataset Organization
────────────────────────────
Input: Document objects

Process:
├─ Get/create dataset
├─ Store document metadata
├─ Record in DatasetData junction
├─ Update timestamps
└─ Set ownership

Output: Documents organized in dataset

STEP 4: Batch Ingestion
─────────────────────────
Task Config: data_per_batch=20

Process:
├─ Group documents in batches
├─ Process each batch
├─ Store batch progress
└─ Handle failures per batch

Output: All documents added to dataset

STEP 5: Metadata Tracking
─────────────────────────
Stored in Relational DB:

documents table:
  ├─ id: document UUID
  ├─ dataset_id: FK to dataset
  ├─ file_path: original location
  ├─ file_type: ".pdf", ".txt", etc
  ├─ content_hash: for deduplication
  ├─ created_at: timestamp
  └─ owner_id: user who added

STEP 6: Permission Assignment
──────────────────────────────
ACL (Access Control List) Table:

Insert records:
  principal_id: [user_id]
  dataset_id: [dataset_id]
  action: ["read", "write", "delete", "share"]

User now has access to this dataset
```

---

## 📊 Từng Bước Xử Lí Dữ Liệu (COGNIFY Phase)

### Workflow: Documents → Knowledge Graph

```
STEP 1: Document Classification
────────────────────────────────
Task: classify_documents()

Input: Documents

Process:
├─ LLM analyzes each document
├─ Identifies type (research, news, code, etc)
├─ Sets category/tags
└─ Determines processing strategy

Output: Documents with classification

STEP 2: Text Chunking
──────────────────────
Task: extract_chunks_from_documents()

Config:
├─ chunk_size: 512 (tokens)
├─ chunks_per_batch: 50
└─ chunker: TextChunker (default)

Process:
├─ Split documents by paragraphs
├─ Respect semantic boundaries
├─ Create DocumentChunk DataPoints
├─ Each chunk has:
│   {
│     id: UUID (deterministic from doc_id + index),
│     text: str,
│     chunk_size: int,
│     is_part_of: Document,
│     chunk_index: int,
│     metadata: {
│       "index_fields": ["text"]
│     }
│   }
└─ Chunks batched for next step

Output: DocumentChunk objects

STEP 3: Vector Embedding & Storage
──────────────────────────────────
For each chunk:

1. Extract index_fields (text)
   └─ "Machine learning is AI subset..."

2. Generate embedding
   └─ Text → Embedding model → Vector (768-4096 dimensions)
      Vector: [0.21, -0.45, 0.89, ..., -0.12]

3. Store in Vector DB (LanceDB)
   └─ key: chunk_id
   └─ value: {
        "vector": [768 values],
        "text": original_text,
        "chunk_id": UUID,
        "metadata": {...}
      }

4. Create search index
   └─ Enable fast similarity search

Output: Vectors indexed and searchable

STEP 4: Entity Extraction
─────────────────────────
Task: extract_graph_from_data()

Input: Chunks (text)

Process:
├─ For each chunk, LLM extracts:
│
│  Entities (Named Entity Recognition):
│  ├─ Type: Person, Place, Organization, Concept, etc
│  └─ Examples:
│     • "Albert Einstein" → Person
│     • "Princeton" → Organization
│     • "Machine Learning" → Concept
│
│  Relationships (Relationship Extraction):
│  ├─ Type: worked_at, created_by, is_a, etc
│  └─ Examples:
│     • Einstein --worked_at--> Princeton
│     • ML --is_a--> AI
│
│  Context Enrichment:
│  └─ Properties, confidence scores, etc
│
└─ Apply Ontology (optional)
   └─ Validate/normalize entity types

Output: Entity lists & relationship triplets

STEP 5: Graph Construction
───────────────────────────
Task: add_data_points() → graph storage

Process:
├─ Convert entities to nodes
│  └─ CREATE (entity:Type {name, properties})
│
├─ Convert relationships to edges
│  └─ CREATE (entity1) -[rel:TYPE]-> (entity2)
│
├─ Deduplicate
│  ├─ Check if entity already exists
│  ├─ Merge properties if exists
│  └─ Prevent duplicates
│
├─ Batch insert to Graph DB
│  └─ Multiple queries in transaction
│
└─ Create indices
   └─ Speed up entity lookups

Output: Knowledge graph in Graph DB

STEP 6: Summarization
──────────────────────
Task: summarize_text()

Three levels:

1. Chunk Summaries
   └─ Summarize each chunk
   └─ Store with chunk

2. Document Summaries
   └─ Summarize all chunks of document
   └─ Store with document

3. Dataset Summaries
   └─ Summarize all documents
   └─ Store as global summary

Output: Multi-level summaries indexed

STEP 7: Indexing & Caching
──────────────────────────
Task: index_data_points()

Process:
├─ Create full-text indices
├─ Build semantic indices
├─ Cache frequently accessed data
├─ Prepare retrieval indices
└─ Optimize for search

Output: All data indexed and optimized

STEP 8: Pipeline Completion
───────────────────────────
Record in Pipeline Run:

pipeline_runs table:
  ├─ id: run UUID
  ├─ pipeline_name: "cognify_pipeline"
  ├─ status: "completed" | "failed"
  ├─ dataset_id: FK
  ├─ user_id: FK
  ├─ started_at: timestamp
  ├─ completed_at: timestamp
  ├─ entity_count: number extracted
  ├─ relationship_count: number extracted
  ├─ error_details: if failed
  └─ metrics: performance stats
```

---

## 💾 Lưu Trữ: Vector DB & Graph DB

### Vector Database Detailed

```
Structure:
┌──────────────────────────────────┐
│  Vector Collection               │
│  (One per indexed field)         │
├──────────────────────────────────┤
│  Key: chunk_id (UUID)            │
│  Value: {                        │
│    "vector": [768 floats],       │
│    "metadata": {                 │
│      "text": "...",              │
│      "chunk_index": 0,           │
│      "is_part_of": doc_uuid,    │
│      "created_at": timestamp     │
│    }                             │
│  }                               │
└──────────────────────────────────┘

For Text Field:
  Collection: DocumentChunk_text
  └─ All text chunks' embeddings

For Entity Description:
  Collection: Entity_description
  └─ All entity descriptions' embeddings
```

### Graph Database Detailed

```
Structure:
┌──────────────────────────────────┐
│  Graph Store (Kuzu)              │
├──────────────────────────────────┤
│  Nodes (Entities)                │
│  ├─ id: unique_id                │
│  ├─ label: "Person", "Place"     │
│  ├─ properties: {                │
│  │   name: "Albert Einstein",    │
│  │   description: "...",         │
│  │   properties: {...}           │
│  │ }                             │
│  └─ embedding: [768 floats]      │
│                                  │
│  Edges (Relationships)           │
│  ├─ id: unique_id                │
│  ├─ type: "worked_at"            │
│  ├─ source_node: node_id         │
│  ├─ target_node: node_id         │
│  ├─ properties: {                │
│  │   context: "...",             │
│  │   confidence: 0.95            │
│  │ }                             │
│  └─ created_at: timestamp        │
│                                  │
│  Triplets (for navigation)       │
│  ├─ (subject) --relation--> (object)
│  ├─ Denormalized for fast queries
│  └─ Embedded for semantic search │
└──────────────────────────────────┘

Example Graph:
  (Albert Einstein: Person)
        ↓ worked_at [1933]
  (Princeton: Organization)
        ↓ located_in
  (New Jersey: Place)
        ↓ part_of
  (United States: Place)
```

---

## 🔍 Tìm Kiếm & Truy Vấn (SEARCH Phase)

### Search Type: GRAPH_COMPLETION (Recommended)

```
Query: "Who did Albert Einstein work with?"

┌──────────────────────────────┐
│ STEP 1: Parse Query          │
├──────────────────────────────┤
│ Extract entities:            │
│ └─ "Albert Einstein" (Person)│
│                              │
│ Identify intent:             │
│ └─ Find connections          │
└────────────┬─────────────────┘
             │
┌────────────▼─────────────────┐
│ STEP 2: Semantic Search      │
├──────────────────────────────┤
│ Query embedding:             │
│ "worked with" → Vector       │
│                              │
│ Search in Vector DB:         │
│ Find K nearest chunks        │
│ with high similarity         │
│                              │
│ Results:                     │
│ └─ Top K relevant chunks     │
└────────────┬─────────────────┘
             │
┌────────────▼─────────────────┐
│ STEP 3: Graph Traversal      │
├──────────────────────────────┤
│ Find entity in graph:        │
│ MATCH (n:Person {          │
│   name: "Albert Einstein"    │
│ })                           │
│                              │
│ Traverse relationships:      │
│ MATCH (n) --[r]--> (m)      │
│ WHERE r.type = "worked_with" │
│                              │
│ Get connected entities:      │
│ └─ List of people he worked │
│    with + context            │
└────────────┬─────────────────┘
             │
┌────────────▼─────────────────┐
│ STEP 4: Context Assembly     │
├──────────────────────────────┤
│ Combine:                     │
│ • Semantic results (chunks)  │
│ • Graph results (entities)   │
│ • Relationship context       │
│                              │
│ Build prompt:                │
│ "Based on documents: ..."    │
│ "And relationships: ..."     │
└────────────┬─────────────────┘
             │
┌────────────▼─────────────────┐
│ STEP 5: LLM Synthesis        │
├──────────────────────────────┤
│ LLM reads:                   │
│ • Documents with context     │
│ • Graph relationships        │
│ • Query                      │
│                              │
│ Generates:                   │
│ └─ Natural language answer   │
│    "Albert Einstein worked   │
│     with Niels Bohr,         │
│     Max Planck, and others   │
│     at various institutions" │
└──────────────────────────────┘
```

### Search Type: RAG_COMPLETION

```
Query: "What is Machine Learning?"

┌────────────────────────────────┐
│ STEP 1: Vector Similarity      │
├────────────────────────────────┤
│ Query → Embedding:             │
│ "Machine Learning" → Vector    │
│                                │
│ Search Vector DB:              │
│ Find top K similar chunks      │
│ based on cosine similarity     │
│                                │
│ Results:                       │
│ Top 5 chunks about ML          │
└────────────┬───────────────────┘
             │
┌────────────▼───────────────────┐
│ STEP 2: Ranking & Filtering    │
├────────────────────────────────┤
│ Score chunks:                  │
│ • Similarity score             │
│ • Relevance to query           │
│ • Source quality               │
│                                │
│ Filter:                        │
│ • Keep top N results           │
│ • Minimum score threshold      │
└────────────┬───────────────────┘
             │
┌────────────▼───────────────────┐
│ STEP 3: Context Preparation    │
├────────────────────────────────┤
│ Concatenate chunks:            │
│                                │
│ Context = """                  │
│ Document 1: "Machine learning  │
│ is a subset of AI..."          │
│                                │
│ Document 2: "ML uses training  │
│ data..."                       │
│ """                            │
└────────────┬───────────────────┘
             │
┌────────────▼───────────────────┐
│ STEP 4: LLM Generation         │
├────────────────────────────────┤
│ Prompt:                        │
│ """Based on: [context]         │
│ Answer: [query]"""             │
│                                │
│ LLM generates answer:          │
│ "Machine Learning is a subset  │
│ of artificial intelligence     │
│ that focuses on training       │
│ models with data..."           │
│                                │
│ Include citations:             │
│ [Source: doc1, chunk 3]        │
└────────────────────────────────┘
```

### Search Type: CHUNKS (Raw Retrieval)

```
Query: "neural networks"

┌────────────────────────────────┐
│ Vector Similarity Search       │
├────────────────────────────────┤
│ Query embedding                │
│ ↓                              │
│ Search Vector DB               │
│ ↓                              │
│ Return top K chunks            │
│                                │
│ Results:                       │
│ [                              │
│   {                            │
│     chunk_id: "chunk-123",     │
│     text: "Neural networks...",│
│     similarity: 0.92           │
│   },                           │
│   {                            │
│     chunk_id: "chunk-456",     │
│     text: "Deep learning...",  │
│     similarity: 0.87           │
│   },                           │
│   ...                          │
│ ]                              │
│                                │
│ No LLM involved                │
│ Direct text retrieval          │
└────────────────────────────────┘
```

### Hybrid Search (Graph + Vector)

```
Query: "Who invented transformers?"

┌──────────────────────────────────┐
│ Search Type: GRAPH_COMPLETION    │
│ with use_combined_context=True   │
├──────────────────────────────────┤
│                                  │
│ VECTOR SEARCH                    │
│ └─ Find related chunks about:    │
│    • Transformers               │
│    • Deep learning              │
│    • Neural networks            │
│                                  │
│ GRAPH SEARCH                     │
│ └─ Find entities:               │
│    • People (inventors)         │
│    • Papers (publications)      │
│    • Relationships              │
│                                  │
│ COMBINATION                      │
│ └─ Merge results:               │
│    1. Relevant documents        │
│    2. Related entities          │
│    3. Connection paths          │
│                                  │
│ CONTEXT + LLM                    │
│ └─ Generate comprehensive answer│
│    with sources                 │
└──────────────────────────────────┘
```

---

## 👥 User & Dataset Management

### User Model & Authentication

```python
# User Model Structure
class User(Principal):
    __tablename__ = "users"

    id: UUID                        # Primary key
    email: str                      # Unique identifier
    hashed_password: str            # Encrypted
    is_verified: bool               # Email verified

    # Tenant association
    tenant_id: UUID                 # Current tenant
    tenants: List[Tenant]           # All tenants user belongs to

    # Role assignment
    roles: List[Role]               # User's roles

    # Access control
    acls: List[ACL]                 # Permissions

    # Metadata
    created_at: datetime
    is_active: bool

# Default User (auto-created)
default_user = User(
    email="default_user@example.com",
    is_verified=True,
    is_active=True
)
```

### Dataset Model

```python
class Dataset(Base):
    __tablename__ = "datasets"

    id: UUID                        # Primary key
    name: str                       # Dataset name

    # Ownership & tenancy
    owner_id: UUID                  # FK to user
    tenant_id: UUID                 # FK to tenant (optional)

    # Metadata
    created_at: datetime
    updated_at: datetime

    # Relations
    acls: List[ACL]                 # Access control
    data: List[Data]                # Documents in dataset

# Example:
dataset = Dataset(
    id=uuid4(),
    name="my_documents",
    owner_id=user.id,
    tenant_id=None                  # Single-user dataset
)
```

### Access Control (ACL)

```python
# ACL Model
class ACL(Base):
    __tablename__ = "acl"

    id: UUID

    # Principal (who)
    principal_id: UUID              # User or Role

    # Resource (what)
    dataset_id: UUID                # Which dataset

    # Action (what can do)
    action: str                     # "read", "write", "delete", "share"

    # Metadata
    created_at: datetime
    granted_by: UUID               # Who granted this

# Example: User can read dataset
acl = ACL(
    principal_id=user.id,
    dataset_id=dataset.id,
    action="read"
)

# Permissions are checked per-file:
# 1. resolve_authorized_user_datasets()
#    └─ Get all datasets user can access
#
# 2. For each file in dataset:
#    check_permission_on_dataset()
#    └─ Verify user has "read" or "write"
```

### Multi-User Access Scenarios

````
SCENARIO 1: Single User (Default)
──────────────────────────────────
User1 creates dataset "docs"
└─ ACL: (User1, "docs", "read,write,delete,share")
└─ Only User1 can access

```python
await cognee.add(data, dataset_name="docs")
# Only User1 can do this
````

SCENARIO 2: User Shares Dataset
─────────────────────────────────
User1 has dataset "docs"
User1 grants User2 "read" permission
└─ ACL: (User2, "docs", "read")
└─ User2 can search but not modify

```python
# User2 can search
results = await cognee.search(query, datasets=["docs"])

# User2 cannot add/modify
await cognee.add(data, dataset_name="docs")  # DENIED
```

SCENARIO 3: Multi-Tenant
────────────────────────
Organization1 has Tenant1
├─ User1 (member)
├─ User2 (member)
└─ Dataset1 (shared in tenant)

```python
# User1 adds data (creates in Tenant1)
await cognee.add(data, dataset_name="shared_docs")
# tenant_id = organization1.tenant_id
# owner_id = user1.id

# User2 (in same tenant) can access
# ACL resolved through tenant membership
results = await cognee.search(query)
# Automatically filters to User2's tenant
```

SCENARIO 4: Authorization Flow
───────────────────────────────
When cognee.add() called:

1. Get user
   if user is None:
   user = get_default_user()

2. Resolve dataset
   user, dataset = await resolve_authorized_user_dataset(
   dataset_name="my_docs",
   user=user
   )

   # Checks if user can access this dataset

   # Creates if doesn't exist & user is owner

3. Check permissions
   if not has_permission(user, dataset, "write"):
   raise PermissionDenied()

4. Process with user context
   pipeline_run = await run_pipeline(
   user=user,
   datasets=[dataset.id]
   )

````

---

## 🔐 Sessions & Caching

### Sessions Management

```python
# Session Structure
class Session:
    """Tracks user interaction within cognee"""

    session_id: UUID               # Unique session ID
    user_id: UUID                  # FK to user

    created_at: datetime           # Session start
    last_activity: datetime        # Last request
    expires_at: datetime           # Expiration time

    context: dict = {              # Session context
        "dataset_ids": [...],      # User's accessible datasets
        "permissions": {...},      # Cached permissions
        "user_preferences": {}     # User settings
    }

    metadata: dict = {
        "ip_address": "...",
        "user_agent": "...",
        "tenant_id": "..."
    }

# Usage in Cognee
from cognee.context_global_variables import (
    set_session_user_context_variable
)

# Set session context
set_session_user_context_variable(
    session_id="sess-123",
    user=user,
    dataset_ids=[dataset_id]
)

# Within this session:
# • All queries filtered to user's datasets
# • Permissions cached for performance
# • User context available throughout
````

### Caching Strategies

````
LEVEL 1: Pipeline Cache
──────────────────────
Caches task outputs

```python
await cognee.add(
    data=documents,
    use_pipeline_cache=True  # Enable caching
)

# First run: process everything
# Second run (same data): skip processed items
````

Result:
├─ Chunk embeddings cached
├─ Entity extractions cached
├─ Graph structure cached
└─ Reduces redundant LLM calls

LEVEL 2: Query Result Cache
──────────────────────────
Caches search results

```python
# First query
results = await cognee.search(
    "What is machine learning?"
)
# Result cached with key = hash(query)

# Second query (same)
results = await cognee.search(
    "What is machine learning?"
)
# Returns from cache immediately
```

LEVEL 3: Vector Index Cache
──────────────────────────
Pre-computed similarity indices

Vector DB optimizations:
├─ Approximate Nearest Neighbor (ANN) indices
├─ Quantized embeddings
├─ Hierarchical Navigable Small World (HNSW)
└─ Enables fast semantic search (100ms for 1M vectors)

LEVEL 4: Graph Traversal Cache
──────────────────────────────
Cached entity relationships

```python
# First graph traversal
entity = graph.find_entity("Albert Einstein")
related = entity.get_relationships()
# Result cached

# Accessing same entity again
entity = graph.find_entity("Albert Einstein")
# Returns from cache
```

CACHE MANAGEMENT
────────────────
Clear caches:

```python
# Clear pipeline cache
await cognee.prune.prune_system(metadata=False)

# Clear all caches including metadata
await cognee.prune.prune_system(metadata=True)

# Clear specific dataset cache
await cognee.delete(dataset_ids=[dataset_id])
```

````

---

## 💻 Code Examples Thực Tế

### Example 1: End-to-End Single User

```python
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def single_user_workflow():
    """Complete workflow for one user"""

    # Prune for clean slate
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)

    # ===== PHASE 1: ADD DATA =====
    documents = [
        "Machine learning is a subset of AI...",
        "/path/to/research_paper.pdf",
        "https://example.com/article"
    ]

    # Add data (user=None → default user)
    add_run = await cognee.add(
        data=documents,
        dataset_name="knowledge_base",
        incremental_loading=True,
        data_per_batch=20
    )

    print(f"ADD Status: {add_run.status}")
    print(f"Dataset ID: {add_run.dataset_id}")

    # ===== PHASE 2: COGNIFY (Build Graph) =====
    cognify_run = await cognee.cognify(
        datasets=["knowledge_base"],
        chunk_size=512,
        chunks_per_batch=50,
        run_in_background=False
    )

    print(f"COGNIFY Status: {cognify_run.status}")

    # ===== PHASE 3: SEARCH =====
    # Get all datasets accessible to this user
    datasets = await cognee.datasets.get_datasets()
    print(f"User's datasets: {[d.name for d in datasets]}")

    # Search in the knowledge graph
    queries = [
        ("What is machine learning?", cognee.SearchType.GRAPH_COMPLETION),
        ("Find relevant passages", cognee.SearchType.CHUNKS),
        ("Get a summary", cognee.SearchType.SUMMARIES),
    ]

    for query_text, search_type in queries:
        results = await cognee.search(
            query_text=query_text,
            query_type=search_type,
            top_k=5,
            datasets=["knowledge_base"]  # Explicit dataset
        )

        print(f"\nQ: {query_text}")
        for result in results:
            print(f"  • {result[:100]}...")

asyncio.run(single_user_workflow())
````

### Example 2: Multi-User with Shared Dataset

```python
import cognee
import asyncio
from cognee.modules.users.models import User

async def multi_user_workflow():
    """Multiple users sharing dataset"""

    # ===== SETUP: Create users =====
    # In real app, authenticate users
    user1 = User(
        email="alice@company.com",
        is_active=True,
        is_verified=True
    )

    user2 = User(
        email="bob@company.com",
        is_active=True,
        is_verified=True
    )

    # ===== USER1: Creates & adds data =====
    add_run = await cognee.add(
        data=["Company research papers..."],
        dataset_name="company_knowledge",
        user=user1
    )

    dataset_id = add_run.dataset_id
    print(f"User1 created dataset: {dataset_id}")

    # User1 builds graph
    await cognee.cognify(
        datasets=[dataset_id],
        user=user1
    )

    # ===== USER1: Shares dataset =====
    # Grant read permission to User2
    await cognee.modules.users.permissions.methods.give_permission_on_dataset(
        principal_id=user2.id,
        dataset_id=dataset_id,
        action="read"  # Can search but not modify
    )

    # ===== USER2: Searches shared data =====
    # User2 can now search
    results = await cognee.search(
        query_text="What are key findings?",
        user=user2,
        datasets=[dataset_id]  # Explicit dataset
    )

    print(f"User2 found {len(results)} results")

    # User2 cannot modify (no write permission)
    try:
        await cognee.add(
            data=["More documents..."],
            dataset_name="company_knowledge",
            user=user2  # Will fail - no permission
        )
    except Exception as e:
        print(f"User2 denied: {e}")

asyncio.run(multi_user_workflow())
```

### Example 3: Custom Task & Pipeline

```python
import cognee
from cognee.modules.pipelines import Task, run_pipeline
from cognee.shared.data_models import DataPoint
from pydantic import BaseModel
from typing import List

# Custom DataPoint
class ResearchPaper(DataPoint):
    title: str
    abstract: str
    authors: List[str]
    citations: int

    metadata: dict = {
        "index_fields": ["title", "abstract"]  # These get embedded
    }

# Custom task 1: Parse papers
async def parse_papers(documents):
    """Extract papers from documents"""
    papers = []
    for doc in documents:
        # Parse document
        paper = ResearchPaper(
            id=uuid4(),
            title=extract_title(doc),
            abstract=extract_abstract(doc),
            authors=extract_authors(doc),
            citations=count_citations(doc)
        )
        papers.append(paper)

    yield papers  # Yield batch

# Custom task 2: Analyze papers
async def analyze_papers(papers):
    """Enrich papers with analysis"""
    for paper in papers:
        # Add analysis
        paper.metadata["is_seminal"] = paper.citations > 100
        paper.metadata["research_area"] = classify_area(paper.title)

    yield papers

# Custom task 3: Store
async def store_papers(papers):
    """Store to databases"""
    # This uses built-in add_data_points
    from cognee.tasks.storage import add_data_points

    await add_data_points(papers)
    yield papers

# Build custom pipeline
async def custom_research_pipeline():
    tasks = [
        Task(parse_papers, task_config={"batch_size": 10}),
        Task(analyze_papers, task_config={"batch_size": 10}),
        Task(store_papers, task_config={"batch_size": 10}),
    ]

    # Run pipeline
    async for run_info in run_pipeline(
        tasks=tasks,
        data=paper_documents,
        datasets=[dataset_id],
        user=user,
        pipeline_name="research_analysis"
    ):
        print(f"Status: {run_info.status}")
        print(f"Progress: {run_info.progress}")

    # Search results
    results = await cognee.search(
        "Find seminal papers in ML",
        datasets=[dataset_id]
    )

    return results

asyncio.run(custom_research_pipeline())
```

### Example 4: Permission Checking

```python
import cognee
from cognee.modules.users.permissions.methods import (
    check_permission_on_dataset,
    get_specific_user_permission_datasets,
    give_permission_on_dataset
)

async def permission_example():
    """Demonstrate permission system"""

    # User 1 creates dataset
    user1_datasets = await cognee.datasets.get_datasets(user=user1)
    dataset = user1_datasets[0]

    # Check if User2 has access
    can_read = await check_permission_on_dataset(
        principal_id=user2.id,
        dataset_id=dataset.id,
        action="read"
    )
    print(f"User2 can read: {can_read}")  # False

    # User1 grants permission
    await give_permission_on_dataset(
        principal_id=user2.id,
        dataset_id=dataset.id,
        action="read"
    )

    # Check again
    can_read = await check_permission_on_dataset(
        principal_id=user2.id,
        dataset_id=dataset.id,
        action="read"
    )
    print(f"User2 can read: {can_read}")  # True

    # Get all datasets User2 can access
    user2_accessible = await get_specific_user_permission_datasets(
        principal_id=user2.id,
        action="read"
    )
    print(f"User2 can access: {[d.name for d in user2_accessible]}")

asyncio.run(permission_example())
```

### Example 5: Caching & Session Management

```python
import cognee
from cognee.context_global_variables import (
    set_session_user_context_variable,
    get_session_user_context_variable
)

async def caching_example():
    """Demonstrate caching & sessions"""

    # ===== SCENARIO 1: With pipeline cache =====
    print("Processing with cache enabled...")

    add_run1 = await cognee.add(
        data=["Document 1", "Document 2"],
        dataset_name="cached_docs",
        use_pipeline_cache=True
    )
    # First run: full processing

    add_run2 = await cognee.add(
        data=["Document 1", "Document 2"],
        dataset_name="cached_docs",
        use_pipeline_cache=True
    )
    # Second run: skips already processed items (faster)

    # ===== SCENARIO 2: Session context =====
    session_id = "session-12345"

    # Set session context
    set_session_user_context_variable(
        session_id=session_id,
        user=user,
        dataset_ids=[dataset_id]
    )

    # Within this session, all operations use cached context
    results = await cognee.search(
        "Query 1",
        session_id=session_id
    )

    results = await cognee.search(
        "Query 2",
        session_id=session_id
    )
    # Both queries benefit from session cache

    # ===== SCENARIO 3: Clear caches =====
    # Clear pipeline cache only
    await cognee.prune.prune_system(metadata=False)

    # Clear everything
    await cognee.prune.prune_system(metadata=True)

asyncio.run(caching_example())
```

---

## 📊 Complete Flow Diagram

```
                    ┌─────────────────┐
                    │  User Input     │
                    │  (Data + Query) │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ Authentication  │
                    │ (Get/Create     │
                    │  User)          │
                    └────────┬────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
        ┌───▼────┐    ┌──────▼──────┐   ┌────▼─────┐
        │  ADD    │    │  COGNIFY    │   │ SEARCH   │
        └───┬────┘    └──────┬──────┘   └────┬─────┘
            │                │               │
    1. Ingestion      1. Chunking     1. Vector search
    2. Storage        2. Embedding    2. Graph traverse
    3. Metadata       3. Extraction   3. Context gather
                      4. Graph build  4. LLM generate
            │                │               │
            └────┬───────────┬───────────────┘
                 │           │
        ┌────────▼───────────▼──────────┐
        │   DATABASE LAYER              │
        ├───────────────────────────────┤
        │ Relational: Docs, Metadata    │
        │ Vector: Embeddings            │
        │ Graph: Entities, Relations    │
        └───────────────────────────────┘
```

---

## 🎯 Summary

**Cognee Architecture:**

1. **Atomic Units** → DataPoints (structured with Pydantic)
2. **Processing** → Tasks (wrap callables with batching)
3. **Orchestration** → Pipelines (chain tasks with control)
4. **Storage** → 3 Databases (relational, vector, graph)
5. **Access** → User/Dataset/ACL (fine-grained permissions)
6. **Retrieval** → Multiple search methods (hybrid, semantic, graph)
7. **Performance** → Caching & sessions (optimized queries)

**Key Takeaway:**
Cognee = DataPoints + Tasks + Pipelines → 3 Databases + Smart Search + Multi-user Security

---

**Tạo:** December 28, 2025
**Dựa Trên:** Official Cognee Docs + Source Code Analysis
