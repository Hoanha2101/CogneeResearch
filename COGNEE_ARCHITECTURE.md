# 🧠 COGNEE ARCHITECTURE - TÀI LIỆU TOÀN DIỆN

## 📋 MỤC LỤC

1. [Tổng Quan](#tổng-quan)
2. [Kiến Trúc Hệ Thống](#kiến-trúc-hệ-thống)
3. [Quy Trình Hoạt Động](#quy-trình-hoạt-động)
4. [Các Thành Phần Chính](#các-thành-phần-chính)
5. [Pipeline Xử Lý Dữ Liệu](#pipeline-xử-lý-dữ-liệu)
6. [Hệ Thống Lưu Trữ](#hệ-thống-lưu-trữ)
7. [Tìm Kiếm & Truy Vấn](#tìm-kiếm--truy-vấn)
8. [Các Khái Niệm Nâng Cao](#các-khái-niệm-nâng-cao)
9. [Cách Sử Dụng Chi Tiết](#cách-sử-dụng-chi-tiết)

---

## 🎯 Tổng Quan

**Cognee** là một framework AI nâng cao biến tài liệu và dữ liệu thô thành **Knowledge Graph (Đồ thị Tri thức)** có thể tìm kiếm được. Nó kết hợp:

- **LLM (Large Language Model)** - Xử lý ngôn ngữ tự nhiên
- **Vector Database** - Lưu trữ embedding vector
- **Graph Database** - Lưu trữ mối quan hệ giữa các entity
- **Pipeline Processing** - Xử lý tuần tự các tác vụ

### 🔑 Khái Niệm Cốt Lõi

```
Dữ liệu thô (Documents)
    ↓
[ADD] - Tiếp nhận & Lưu trữ dữ liệu
    ↓
[COGNIFY] - Xử lý & Xây dựng Graph
    ↓
[SEARCH] - Tìm kiếm & Truy vấn thông minh
    ↓
Kết quả & Insights
```

---

## 🏗️ Kiến Trúc Hệ Thống

### Cấu Trúc Thư Mục

```
cognee/
├── api/v1/                          # Public API Layer
│   ├── add/                         # Ingestion API
│   ├── cognify/                     # Processing API
│   ├── search/                      # Search API
│   ├── delete/                      # Deletion API
│   ├── update/                      # Update API
│   └── datasets/                    # Dataset Management
│
├── modules/                         # Core Modules
│   ├── ingestion/                   # Input processing
│   ├── chunking/                    # Text segmentation
│   ├── cognify/                     # Knowledge extraction
│   ├── engine/                      # Storage engine
│   ├── graph/                       # Graph operations
│   ├── search/                      # Search methods
│   ├── retrieval/                   # Data retrieval
│   ├── pipelines/                   # Task pipeline system
│   ├── ontology/                    # Schema management
│   └── storage/                     # Data persistence
│
├── infrastructure/                  # Low-level Infrastructure
│   ├── llm/                         # LLM integration
│   ├── databases/                   # Database adapters
│   │   ├── graph/                   # Graph DB (Kuzu, Neo4j, etc)
│   │   └── vector/                  # Vector DB (LanceDB, Chroma)
│   └── databases/relational/        # Relational DB (PostgreSQL)
│
├── tasks/                           # Reusable Task Functions
│   ├── ingestion/                   # Data ingestion tasks
│   ├── documents/                   # Document processing
│   ├── graph/                       # Graph extraction
│   ├── storage/                     # Storage operations
│   ├── summarization/               # Summary generation
│   └── web_scraper/                 # Web scraping
│
└── shared/                          # Utilities & Helpers
    ├── logging_utils/               # Logging
    ├── data_models/                 # Data structures
    └── exceptions/                  # Error handling
```

### Layer Architecture

```
┌─────────────────────────────────────────┐
│       User Application Layer            │
│  (Your code using cognee.add/cognify)   │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│          API Layer (v1)                 │
│  add() → cognify() → search()            │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│      Module/Task Layer                  │
│  Ingestion, Chunking, Processing        │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│     Infrastructure Layer                │
│  LLM, Databases, Storage                │
└──────────────┬──────────────────────────┘
               │
┌──────────────▼──────────────────────────┐
│      External Services                  │
│  Gemini API, LanceDB, Kuzu              │
└─────────────────────────────────────────┘
```

---

## 🔄 Quy Trình Hoạt Động

### 3 Giai Đoạn Chính

#### **Giai Đoạn 1: ADD (Tiếp Nhận Dữ Liệu)**

```python
await cognee.add("document content")
```

**Quá trình:**

```
1. Data Resolution
   └─ Xác định loại dữ liệu (text, file path, URL, binary)

2. Content Extraction
   └─ Trích xuất nội dung từ các định dạng khác nhau
      • PDF → OCR extraction
      • Images → Vision model
      • Audio → Transcription
      • Web → Web scraping
      • Plain text → Direct reading

3. Dataset Organization
   └─ Lưu trữ content vào database theo dataset_name

4. Metadata Tracking
   └─ Ghi lại: file name, upload time, user info, permissions

5. Permission Management
   └─ Gán quyền read/write/delete/share cho user
```

#### **Giai Đoạn 2: COGNIFY (Xử Lý & Xây Dựng Graph)**

```python
await cognee.cognify()
```

**Quá trình phức tạp:**

```
INPUT: Raw documents
  ↓
[1] Document Classification
  └─ LLM phân loại: News, Research, Code, etc.

  ↓
[2] Text Chunking (Tách đoạn)
  ├─ TextChunker: Dựa theo đoạn văn
  ├─ LangchainChunker: Recursive splitting với overlap
  └─ Mục đích: Chia nhỏ vừa đủ để LLM xử lý

  ↓
[3] Chunk Embedding & Storage
  ├─ Mỗi chunk → Vector embedding (dùng embedding model)
  └─ Lưu vào Vector Database (LanceDB, Chroma)

  ↓
[4] Entity & Relationship Extraction
  ├─ LLM phân tích mỗi chunk
  ├─ Trích xuất:
  │  • Entities (Người, Địa điểm, Khái niệm)
  │  • Relationships (Mối liên hệ)
  │  • Attributes (Tính chất)
  └─ Áp dụng Ontology (nếu có)

  ↓
[5] Graph Construction
  ├─ Tạo nodes: Entities
  ├─ Tạo edges: Relationships
  └─ Lưu vào Graph Database (Kuzu, Neo4j)

  ↓
[6. Summarization Hierarchy
  ├─ Tóm tắt từng chunk
  ├─ Tóm tắt từng document
  └─ Tóm tắt toàn bộ dataset

  ↓
[7] Indexing & Caching
  ├─ Xây dựng index cho tìm kiếm nhanh
  └─ Cache results cho queries thường gặp

OUTPUT: Complete Knowledge Graph
```

#### **Giai Đoạn 3: SEARCH (Tìm Kiếm & Truy Vấn)**

```python
results = await cognee.search("Your question")
```

**Các phương thức tìm kiếm:**

```
GRAPH_COMPLETION (Default)
  └─ Sử dụng toàn bộ graph + LLM reasoning
     Input: "What are main themes?"
     Process:
       1. Semantic search → Find relevant entities
       2. Graph traversal → Find relationships
       3. LLM synthesis → Generate natural answer
     Output: Conversational response

RAG_COMPLETION
  └─ Retrieval-Augmented Generation
     Input: Query
     Process:
       1. Find relevant chunks via vector search
       2. LLM generates answer based on chunks
     Output: Fact-based response

CHUNKS
  └─ Raw text segment retrieval
     Input: Query
     Process:
       1. Vector similarity search
       2. Rank by relevance
     Output: Top K most relevant text chunks

SUMMARIES
  └─ Hierarchical summary retrieval
     Input: Query
     Process:
       1. Match to summary level
       2. Find relevant summaries
     Output: Multi-level summaries

CODE
  └─ Code-specific search
     Input: Function/class name
     Process:
       1. Understand code structure
       2. Find implementations
     Output: Code snippets + context

CYPHER
  └─ Direct graph queries
     Input: Cypher query
     Process:
       1. Execute on graph database
     Output: Raw graph results

FEELING_LUCKY
  └─ Auto-select best method
```

---

## 📦 Các Thành Phần Chính

### 1. **Ingestion Module** (`modules/ingestion/`)

**Chức năng:** Tiếp nhận & xử lý dữ liệu đầu vào

```python
# Các loại dữ liệu hỗ trợ
- Text strings: "Direct content"
- File paths: "/path/to/file.pdf"
- File URLs: "file:///path/to/doc.txt"
- S3 paths: "s3://bucket/file.pdf"
- Web URLs: "https://example.com"
- Binary streams: open("file", "rb")
- Multiple types: [...mixed...]

# Định dạng file hỗ trợ
- Text: .txt, .md, .csv, .json
- Documents: .pdf, .docx, .pptx
- Code: .py, .js, .ts, .java, etc
- Images: .png, .jpg, .jpeg (OCR)
- Audio: .mp3, .wav (transcription)
```

**Các class chính:**

- `resolve_data_directories()` - Xác định vị trí dữ liệu
- `ingest_data()` - Tiếp nhận & lưu trữ
- `save_data_to_file()` - Lưu vào file system

### 2. **Chunking Module** (`modules/chunking/`)

**Chức năng:** Chia nhỏ documents thành chunks có thể xử lý

```
Chunking Strategies:

TextChunker (Recommended)
  └─ Paragraph-based chunking
     • Tôn trọng cấu trúc văn bản
     • Giữ ngữ cảnh tốt hơn
     • Default choice

LangchainChunker
  └─ Recursive character splitting
     • Character-based splitting
     • Có overlap giữa chunks
     • Tốt cho dữ liệu không có cấu trúc

CsvChunker
  └─ CSV-specific chunking
     • Xử lý structured data
```

**Ví dụ:**

```
Original text:
"Paragraph 1. Paragraph 2. Paragraph 3..."

After chunking:
Chunk 1: "Paragraph 1. [Meta: id=chunk-1, size=256]"
Chunk 2: "Paragraph 2. [Meta: id=chunk-2, size=234]"
Chunk 3: "Paragraph 3. [Meta: id=chunk-3, size=289]"
```

### 3. **Ontology Module** (`modules/ontology/`)

**Chức năng:** Định nghĩa schema cho knowledge graph

```
Ontology là bộ quy tắc mô tả:
  • Các loại Entity (Concept)
  • Các loại Relationship (Relation)
  • Constraints & Properties

Ví dụ Ontology cho Research Papers:
  Entities:
    - Author (properties: name, affiliation)
    - Paper (properties: title, year, abstract)
    - Method (properties: name, description)

  Relationships:
    - wrote (Author → Paper)
    - uses (Paper → Method)
    - citedBy (Paper → Paper)

Default Ontology:
  └─ Generic schema cho mọi domain
     Entities: Person, Place, Organization, Concept
     Relationships: relatedTo, describedBy, etc
```

**Matching Strategies:**

- `FuzzyMatchingStrategy` - Fuzzy matching (Default)
- `ExactMatchingStrategy` - Exact string match

### 4. **Storage/Engine Module** (`modules/engine/`)

**Chức năng:** Quản lý lưu trữ dữ liệu

```
Relational Database (Metadata)
  ├─ Users & Authentication
  ├─ Datasets & Permissions
  ├─ Documents & Chunks
  └─ Pipeline runs & Status

Vector Database (Embeddings)
  ├─ Chunk embeddings (768-4096 dimensions)
  └─ Similarity search indices

Graph Database (Knowledge Graph)
  ├─ Entities (Nodes)
  ├─ Relationships (Edges)
  └─ Properties & Metadata
```

### 5. **Retrieval Module** (`modules/retrieval/`)

**Chức năng:** Truy xuất dữ liệu theo các phương thức khác nhau

```
Retrievers:
  ├─ chunks_retriever - Retrieve text chunks
  ├─ graph_completion_retriever - Graph + LLM
  ├─ EntityCompletionRetriever - Entity lookup
  ├─ summaries_retriever - Summary retrieval
  ├─ cypher_search_retriever - Graph queries
  └─ triplet_retriever - Entity relationships

Context Providers:
  └─ Extend context với additional information
```

### 6. **Pipelines Module** (`modules/pipelines/`)

**Chức năng:** Orche Rate công việc xử lý

```
Task System:

class Task:
  - executable: Function/Coroutine to run
  - task_type: "Coroutine", "Async Generator", etc
  - execute(): Run task & yield results
  - batch_size: Items per batch

Pipeline Execution:
  Task 1 → Task 2 → Task 3 → ... → Result

  Features:
  ├─ Sequential execution
  ├─ Batch processing
  ├─ Error handling
  ├─ Progress tracking
  └─ Pipeline caching
```

---

## 🔄 Pipeline Xử Lý Dữ Liệu

### ADD Pipeline

```python
tasks = [
    Task(resolve_data_directories, include_subdirectories=True),
    Task(ingest_data, dataset_name, user, ...),
]

run_pipeline(
    tasks=tasks,
    data=data,
    pipeline_name="add_pipeline",
    incremental_loading=True,
    data_per_batch=20
)
```

**Flow:**

```
1. resolve_data_directories()
   └─ Find & validate data locations

2. ingest_data()
   ├─ Extract content
   ├─ Save to dataset
   └─ Create metadata
```

### COGNIFY Pipeline

```
1. classify_documents()
   └─ Determine document type

2. extract_chunks_from_documents()
   ├─ Apply chunking strategy
   └─ Generate chunk embeddings

3. extract_graph_from_data()
   ├─ Entity extraction
   ├─ Relationship extraction
   └─ Create graph structure

4. add_data_points()
   ├─ Save entities to database
   └─ Save relationships

5. summarize_text()
   ├─ Generate chunk summaries
   ├─ Generate document summaries
   └─ Generate dataset summary

6. [Optional] Temporal processing
   └─ Extract events & timestamps
```

---

## 💾 Hệ Thống Lưu Trữ

### Database Architecture

```
┌─────────────────────────────────────┐
│    Relational Database              │
│    (PostgreSQL by default)          │
├─────────────────────────────────────┤
│ Tables:                             │
│  • users                            │
│  • datasets                         │
│  • documents                        │
│  • chunks                           │
│  • pipeline_runs                    │
│  • permissions                      │
│  • graph_nodes                      │
│  • graph_edges                      │
└─────────────────────────────────────┘
         ↑                  ↑
         │                  │
    ┌────▼────┐      ┌──────▼──────┐
    │ Vector  │      │ Graph       │
    │ Database│      │ Database    │
    ├─────────┤      ├─────────────┤
    │LanceDB  │      │ Kuzu        │
    │Chroma   │      │ Neo4j       │
    │pgvector │      │ FalkorDB    │
    └─────────┘      └─────────────┘

    Embeddings      Entities & Relations
    (768-4096d)     (triplets)
```

### Vector Database

```
Mỗi chunk được:
1. Convert to embedding vector (768-4096 dimensions)
2. Lưu vào vector DB với metadata
3. Indexed để semantic search nhanh

Example:
Chunk: "Machine learning is a subset of AI"
Embedding: [0.12, -0.45, 0.78, ..., 0.23]  // 768 numbers
Vector DB stores:
  - Vector ID
  - Vector values
  - Chunk text
  - Chunk metadata
```

### Graph Database

```
Structure:
  Nodes = Entities
  ├─ type: "Person", "Place", "Organization", etc
  ├─ properties: {name, description, ...}
  └─ id: unique identifier

  Edges = Relationships
  ├─ type: "relatedTo", "describedBy", "collaboratedWith"
  ├─ source: source entity
  ├─ target: target entity
  ├─ properties: {strength, context, ...}
  └─ id: unique identifier

Example Knowledge Graph:
  (Albert Einstein) --wrote--> (E=mc²)
         │                         │
         ├──relatedTo-->(Physics)--←
         │
    (Professor at)--> (Princeton)
```

---

## 🔍 Tìm Kiếm & Truy Vấn

### Search Type: GRAPH_COMPLETION

```
Query: "What is the relationship between X and Y?"

Process:
1. Entity Recognition
   └─ Identify entities X and Y in graph

2. Graph Traversal
   ├─ Find all paths between X and Y
   ├─ Calculate relevance scores
   └─ Rank by importance

3. Context Gathering
   ├─ Get entity properties
   ├─ Get relationship descriptions
   └─ Get relevant chunks

4. LLM Synthesis
   ├─ Analyze gathered context
   ├─ Generate reasoning
   └─ Format natural language response

Output: "Based on the knowledge graph, X and Y are
         related through... [detailed explanation]"
```

### Search Type: RAG_COMPLETION

```
Query: "Explain X"

Process:
1. Vector Similarity Search
   ├─ Convert query to embedding
   ├─ Find top-K similar chunks
   └─ Retrieve chunk text & metadata

2. Chunk Ranking
   ├─ Score by relevance
   ├─ Filter by threshold
   └─ Select top chunks

3. Context Building
   └─ Concatenate relevant chunks

4. LLM Generation
   ├─ Use chunks as context
   ├─ Generate answer based on context
   └─ Add citations/sources

Output: "[Detailed answer based on retrieved chunks]
         Sources: doc1.pdf, doc2.pdf, ..."
```

### Search Type: CHUNKS

```
Query: "Find specific information"

Process:
1. Vector Similarity Search
   └─ Find semantically similar chunks

2. Ranking & Filtering
   ├─ Score similarity
   ├─ Filter by threshold
   └─ Rank by relevance

Output: [
  {chunk_id: "chunk-1", text: "...", score: 0.92},
  {chunk_id: "chunk-2", text: "...", score: 0.87},
  ...
]
```

### Advanced: Combined Context Search

```
use_combined_context=True enables:

Hybrid Search = Graph Search + Chunk Search

  Step 1: Graph Search
    └─ Find related entities & relationships

  Step 2: Chunk Search
    └─ Find relevant text passages

  Step 3: Combine
    ├─ Merge context
    ├─ Eliminate duplicates
    └─ Rank consolidated results

  Step 4: Generate Answer
    └─ LLM uses combined context

Result: More comprehensive answers
```

---

## 🎓 Các Khái Niệm Nâng Cao

### 1. Embedding & Vector Space

```
Embedding: Chuyển đổi text thành vector số

Process:
Text: "Machine learning is powerful"
  ↓
Embedding Model (768-dim):
  ↓
Vector: [0.21, -0.45, 0.89, ..., -0.12]

Vector Space Properties:
  • Similar texts → Similar vectors → Close in space
  • Opposite meanings → Opposite directions
  • Distance metrics: Cosine, Euclidean, etc

Benefit: Semantic search (meaning-based not keyword-based)
```

### 2. Knowledge Graph Construction

```
Entity Extraction (NER - Named Entity Recognition):
  Text: "Albert Einstein worked at Princeton in 1933"
  Entities:
    - Albert Einstein (Person)
    - Princeton (Organization)
    - 1933 (Time)

Relationship Extraction (RE):
  Relationships:
    - Albert Einstein --worked_at--> Princeton
    - event_date = 1933

Graph Building:
  Nodes: {Einstein, Princeton, 1933}
  Edges: {worked_at, event_date}
```

### 3. Temporal Graphs (Optional)

```
Temporal Knowledge Graphs track events over time

Enable with:
  await cognee.cognify(temporal_cognify=True)

Structure:
  Nodes: Events (have timestamps)
  Edges: Temporal relationships

Example:
  [Event: "COVID-19 starts"] --before--> [Event: "Lockdown begins"]
       (Jan 2020)                            (Mar 2020)
```

### 4. Multi-User & Permission System

```
User Model:
  ├─ user_id: Unique identifier
  ├─ email: "user@example.com"
  ├─ password: Hashed
  └─ created_at: Timestamp

Dataset Permissions:
  For each dataset & user:
  ├─ read: Can view data
  ├─ write: Can modify data
  ├─ delete: Can remove data
  └─ share: Can grant access to others

Default User:
  └─ Auto-created: "default_user@example.com"
     Used when user=None
```

### 5. Incremental Loading

```
Incremental Loading (default: True)

  Without:
    └─ Re-process entire dataset on update
       Cost: High, Time: Long

  With:
    ├─ Track processed items
    ├─ Only process new/modified items
    └─ Merge with existing graph
       Cost: Low, Time: Fast

Enable:
  await cognee.add(data, incremental_loading=True)
  await cognee.cognify(incremental_loading=True)
```

---

## 📚 Cách Sử Dụng Chi Tiết

### Setup & Configuration

```python
import cognee
from dotenv import load_dotenv
import os

# 1. Load environment variables
load_dotenv()

# Environment variables required:
# LLM_PROVIDER="gemini"
# LLM_MODEL="gemini/gemini-flash-latest"
# LLM_API_KEY="your-key"
# EMBEDDING_PROVIDER="gemini"
# EMBEDDING_MODEL="gemini/text-embedding-004"
# EMBEDDING_API_KEY="your-key"
```

### Example 1: Basic Usage

```python
import cognee
import asyncio

async def main():
    # Step 1: Reset (optional but recommended for clean slate)
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)

    # Step 2: Add data
    text = "Cognee is an AI framework for knowledge graphs."
    await cognee.add(text, dataset_name="my_dataset")

    # Step 3: Process into knowledge graph
    await cognee.cognify(datasets=["my_dataset"])

    # Step 4: Search
    results = await cognee.search(
        query_text="What is Cognee?",
        query_type=SearchType.GRAPH_COMPLETION
    )

    for result in results:
        print(result)

asyncio.run(main())
```

### Example 2: Multiple Files

```python
async def main():
    # Add multiple sources
    await cognee.add([
        "Direct text content",
        "/path/to/document.pdf",
        "file:///absolute/path/to/file.txt",
        "s3://bucket-name/document.json",
        "https://example.com",  # Will be scraped
    ], dataset_name="multi_dataset")

    await cognee.cognify(datasets=["multi_dataset"])

    # Different search types
    results_graph = await cognee.search(
        "Key insights?",
        query_type=SearchType.GRAPH_COMPLETION
    )

    results_rag = await cognee.search(
        "Specific fact?",
        query_type=SearchType.RAG_COMPLETION
    )

    results_chunks = await cognee.search(
        "Find passage",
        query_type=SearchType.CHUNKS
    )
```

### Example 3: Custom Configuration

```python
async def main():
    # Custom vector database
    vector_db_config = {
        "vector_db_provider": "chromadb",
        "vector_db_url": "http://localhost:8000"
    }

    # Custom graph database
    graph_db_config = {
        "graph_database_provider": "neo4j",
        "graph_database_url": "bolt://localhost:7687",
        "graph_database_username": "neo4j",
        "graph_database_password": "password"
    }

    await cognee.add(
        data=text,
        vector_db_config=vector_db_config,
        graph_db_config=graph_db_config
    )

    await cognee.cognify(
        vector_db_config=vector_db_config,
        graph_db_config=graph_db_config
    )
```

### Example 4: Custom Ontology

```python
from cognee.modules.ontology.ontology_config import Config

async def main():
    # Define custom ontology
    config = Config(
        ontology_file_path="path/to/ontology.owl",
        ontology_class_extractor="custom_extractor"
    )

    await cognee.cognify(
        datasets=["my_dataset"],
        config=config
    )
```

### Example 5: Advanced Search

```python
async def main():
    # Combined context search
    results = await cognee.search(
        query_text="Complex question?",
        query_type=SearchType.GRAPH_COMPLETION,
        use_combined_context=True,
        top_k=20,  # Return top 20 results
        triplet_distance_penalty=3.5,  # Relationship distance
        only_context=True  # Return context without generation
    )

    # Cypher query (advanced)
    results_cypher = await cognee.search(
        query_text="MATCH (a:Person)-[r:workedAt]->(b:Organization) RETURN a, r, b",
        query_type=SearchType.CYPHER
    )
```

### Example 6: Background Processing

```python
async def main():
    # Process large dataset in background
    run_info = await cognee.cognify(
        datasets=["large_dataset"],
        run_in_background=True
    )

    # Continue with other tasks
    print(f"Pipeline started: {run_info.pipeline_run_id}")

    # Check status later
    # Check via monitoring APIs
```

---

## 🔧 Custom Chunking

```python
from cognee.modules.chunking.TextChunker import TextChunker
from cognee.modules.chunking.LangchainChunker import LangchainChunker

async def main():
    # Use different chunking strategy
    await cognee.cognify(
        datasets=["my_dataset"],
        chunker=LangchainChunker,  # Instead of TextChunker
        chunk_size=1024,  # Custom chunk size
        chunks_per_batch=50  # Process 50 chunks at a time
    )
```

---

## 📊 Monitoring & Observability

```python
# Enable monitoring with Langfuse
os.environ["LANGFUSE_PUBLIC_KEY"] = "your-key"
os.environ["LANGFUSE_SECRET_KEY"] = "your-key"
os.environ["LANGFUSE_HOST"] = "https://us.langfuse.com"

# Pipeline execution returns run info
run_info = await cognee.add(...)
# run_info contains:
# - pipeline_run_id
# - status
# - error details
# - execution time
# - processing statistics
```

---

## 🎯 Use Cases

### 1. Document Analysis System

```
Documents → Cognee → Search & Analysis
```

### 2. Question Answering System

```
Knowledge Base → Cognee → Q&A Bot
```

### 3. Research Assistant

```
Research Papers → Cognee → Literature Analysis
```

### 4. Code Analysis Tool

```
Codebase → Cognee → Code Search & Understanding
```

### 5. Business Intelligence

```
Reports & Data → Cognee → Insights & Queries
```

---

## ⚙️ Performance Optimization

### Chunk Size Selection

```
General documents: 500-1000 tokens
Technical docs: 1000-2000 tokens
Code: 2000+ tokens
Small documents: 256-512 tokens

Considerations:
- Larger chunks: More context, slower processing
- Smaller chunks: Less context, faster processing
- Balance needed!
```

### Batch Processing

```
await cognee.add(data, data_per_batch=20)  # Process 20 items at a time
await cognee.cognify(chunks_per_batch=50)  # Process 50 chunks at a time

Higher batch size:
  - More memory usage
  - Better throughput
  - Fewer API calls (if using LLM)

Lower batch size:
  - Less memory
  - Slower processing
  - More API calls
```

### Caching & Incremental Loading

```
# Use caching
await cognee.cognify(
    incremental_loading=True,  # Skip already processed
    use_pipeline_cache=True     # Cache intermediate results
)
```

---

## 🚨 Error Handling

```python
try:
    await cognee.add(data)
except Exception as e:
    logger.error(f"Error adding data: {e}")
    # Handle error appropriately

# Check pipeline status
run_info = await cognee.add(data)
if run_info.status == "failed":
    print(f"Error: {run_info.error_details}")
```

---

## 📈 Scaling Considerations

```
For large datasets:

1. Use background processing
   └─ run_in_background=True

2. Adjust batch sizes
   └─ data_per_batch, chunks_per_batch

3. Use appropriate databases
   └─ Graph: Neo4j (distributed)
   └─ Vector: Pinecone, Weaviate (cloud)

4. Implement caching
   └─ Reduce redundant processing

5. Monitor resource usage
   └─ CPU, Memory, Network

6. Consider incremental loading
   └─ Process only new/modified data
```

---

## 🎓 Summary

**Cognee** adalah sistem AI komprehensif yang:

1. **Menerima** data dalam berbagai format
2. **Memproses** data menjadi knowledge graph
3. **Menyimpan** entities, relationships, embeddings
4. **Mencari** dengan multiple strategies
5. **Menghasilkan** insights berbasis AI

Dengan pipeline yang dirancang untuk:

- Handling large datasets efficiently
- Supporting multiple storage backends
- Providing flexible search mechanisms
- Enabling custom ontologies
- Scaling to enterprise needs

**Key Takeaways:**

- ADD → COGNIFY → SEARCH: Three-step workflow
- Vector + Graph databases: Complementary storage
- LLM integration: Intelligent processing
- Pipeline system: Scalable architecture
- Multi-user support: Enterprise-ready

---

**Dibuat:** December 27, 2025
**Framework:** Cognee AI
**LLM Provider:** Gemini
