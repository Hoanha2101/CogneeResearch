# 🎯 COGNEE - QUICK REFERENCE & CHEAT SHEET

## ⚡ 30 Giây Setup

```python
# .env
LLM_PROVIDER="gemini"
LLM_MODEL="gemini/gemini-flash-latest"
LLM_API_KEY="your-key"
EMBEDDING_PROVIDER="gemini"
EMBEDDING_MODEL="gemini/text-embedding-004"
EMBEDDING_API_KEY="your-key"

# main.py
import cognee, asyncio
from dotenv import load_dotenv

load_dotenv()

async def main():
    await cognee.prune.prune_data()
    await cognee.add("Your text here")
    await cognee.cognify()
    results = await cognee.search("Your question?")
    print(results)

asyncio.run(main())
```

---

## 🔑 5 Core Concepts

### 1. **ADD** - Ingest Data

```python
await cognee.add(
    data=["text", "/path/file.pdf", "https://url.com"],
    dataset_name="my_dataset"
)
```

✅ Formats: Text, PDF, Images (OCR), Audio (transcribe), Code, URLs
✅ Auto extracts content from various file types

### 2. **COGNIFY** - Build Knowledge Graph

```python
await cognee.cognify(datasets=["my_dataset"])
```

✅ Chunks text → Extracts entities → Finds relationships → Creates graph

### 3. **SEARCH** - Query the Graph

```python
results = await cognee.search("Your question?")
```

✅ 7 search types: GRAPH_COMPLETION, RAG_COMPLETION, CHUNKS, SUMMARIES, CODE, CYPHER, FEELING_LUCKY

### 4. **Vector Database** - Semantic Search

```
Each chunk → Embedding vector (768-4096 dimensions) → Stored
Query → Similar vector → Find relevant chunks
```

### 5. **Graph Database** - Relationships

```
Entities (nodes) ←→ Relationships (edges)
Person --worked_at--> Company
Document --mentions--> Concept
```

---

## 📊 Architecture in 30 Seconds

```
INPUT (Documents)
   ↓
[INGESTION] Extract text from files/URLs
   ↓
[CHUNKING] Break into manageable pieces
   ↓
[EMBEDDING] Convert to vectors (semantic meaning)
   ↓
[ENTITY EXTRACTION] Find key concepts
   ↓
[RELATIONSHIP EXTRACTION] Connect entities
   ↓
[STORAGE]
├─ Vector DB → Embeddings
├─ Graph DB → Entities & Relationships
└─ Relational DB → Metadata
   ↓
[SEARCH]
├─ Vector similarity
├─ Graph traversal
└─ LLM synthesis
   ↓
OUTPUT (Intelligent answers)
```

---

## 🎬 Full Workflow

```python
import cognee
import asyncio
from dotenv import load_dotenv
from cognee import SearchType

load_dotenv()

async def complete_workflow():
    # 1. CLEANUP
    await cognee.prune.prune_data()

    # 2. ADD DATA
    await cognee.add(
        data=[
            "Machine learning is AI subset",
            "/path/to/document.pdf",
            "https://example.com"
        ],
        dataset_name="knowledge_base",
        incremental_loading=True
    )

    # 3. BUILD GRAPH
    await cognee.cognify(
        datasets=["knowledge_base"],
        chunk_size=512,
        chunks_per_batch=50
    )

    # 4. SEARCH
    queries = [
        ("Simple question", SearchType.GRAPH_COMPLETION),
        ("Find passages", SearchType.CHUNKS),
        ("Get summary", SearchType.SUMMARIES),
    ]

    for query, search_type in queries:
        results = await cognee.search(
            query_text=query,
            query_type=search_type,
            top_k=5
        )
        print(f"Q: {query}")
        print(f"A: {results[0] if results else 'No results'}\n")

asyncio.run(complete_workflow())
```

---

## 💾 3 Databases

### Vector Database (Embedding Storage)

- **Purpose:** Semantic similarity search
- **Stores:** Text chunks as 768-4096 dimensional vectors
- **Providers:** LanceDB (default), Chroma, pgvector
- **Use:** `await cognee.search(..., query_type=SearchType.CHUNKS)`

### Graph Database (Knowledge Storage)

- **Purpose:** Entity & relationship storage
- **Stores:** Nodes (entities), Edges (relationships), Properties
- **Providers:** Kuzu (default), Neo4j, FalkorDB
- **Use:** `await cognee.search(..., query_type=SearchType.GRAPH_COMPLETION)`

### Relational Database (Metadata)

- **Purpose:** User, dataset, document metadata
- **Stores:** Users, datasets, permissions, pipeline runs
- **Providers:** SQLite (default), PostgreSQL
- **Use:** User authentication & data management

---

## 🔍 7 Search Types Explained

| Type                 | Use Case                   | Speed    | Quality    |
| -------------------- | -------------------------- | -------- | ---------- |
| **GRAPH_COMPLETION** | Complex Q&A with reasoning | Medium   | ⭐⭐⭐⭐⭐ |
| **RAG_COMPLETION**   | Fact-based retrieval       | Medium   | ⭐⭐⭐⭐   |
| **CHUNKS**           | Find text passages         | Fast     | ⭐⭐⭐     |
| **SUMMARIES**        | Document summaries         | Fast     | ⭐⭐⭐⭐   |
| **CODE**             | Code analysis              | Medium   | ⭐⭐⭐⭐   |
| **CYPHER**           | Graph queries              | Fast     | ⭐⭐⭐     |
| **FEELING_LUCKY**    | Auto-select method         | Variable | ⭐⭐⭐⭐   |

**Recommended:** Start with `GRAPH_COMPLETION`, use others based on needs.

---

## ⚙️ Configuration Cheat Sheet

```env
# LLM (Gemini)
LLM_PROVIDER="gemini"
LLM_MODEL="gemini/gemini-flash-latest"
LLM_API_KEY="your-api-key"

# Embeddings (Gemini)
EMBEDDING_PROVIDER="gemini"
EMBEDDING_MODEL="gemini/text-embedding-004"
EMBEDDING_API_KEY="your-api-key"

# Databases
VECTOR_DB_PROVIDER="lancedb"              # or chromadb, pgvector
GRAPH_DATABASE_PROVIDER="kuzu"            # or neo4j
# For Neo4j:
# GRAPH_DATABASE_URL="bolt://localhost:7687"
# GRAPH_DATABASE_USERNAME="neo4j"
# GRAPH_DATABASE_PASSWORD="password"

# Optional: Monitoring
LANGFUSE_PUBLIC_KEY="pk_..."
LANGFUSE_SECRET_KEY="sk_..."

# Optional: Storage
STORAGE_BACKEND="local"                   # or s3
# For S3:
# STORAGE_BUCKET_NAME="my-bucket"
# AWS_ACCESS_KEY_ID="key"
# AWS_SECRET_ACCESS_KEY="secret"
```

---

## 🎯 Common Patterns

### Pattern 1: Simple Q&A

```python
await cognee.add("Your documents")
await cognee.cognify()
results = await cognee.search("Your question?")
```

### Pattern 2: Batch Processing

```python
for document in documents:
    await cognee.add(document, dataset_name="batch")
await cognee.cognify(datasets=["batch"])
```

### Pattern 3: Multiple Datasets

```python
await cognee.add(data1, dataset_name="dataset1")
await cognee.add(data2, dataset_name="dataset2")
await cognee.cognify(datasets=["dataset1", "dataset2"])
```

### Pattern 4: Advanced Search

```python
results = await cognee.search(
    query_text="question",
    query_type=SearchType.GRAPH_COMPLETION,
    use_combined_context=True,
    top_k=10,
    only_context=False
)
```

### Pattern 5: Background Processing

```python
# Returns immediately
run_info = await cognee.cognify(run_in_background=True)
print(f"Processing: {run_info.pipeline_run_id}")
# Check status later
```

---

## 📁 Project Structure

```
my_project/
├── .env                    # Configuration ⭐
├── main.py                 # Entry point
├── requirements.txt        # pip install -r requirements.txt
├── data/
│   └── documents/         # Your data files
└── output/
    └── results.json       # Search results
```

**requirements.txt:**

```
cognee>=0.7.0
python-dotenv
```

---

## 🚀 Quick Start (Copy-Paste)

```python
# main.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def main():
    print("🧹 Cleaning up...")
    await cognee.prune.prune_data()

    print("📝 Adding data...")
    await cognee.add("Machine learning is AI focused on data")

    print("🧠 Building graph...")
    await cognee.cognify()

    print("🔍 Searching...")
    results = await cognee.search("What is machine learning?")

    print("\n✅ Results:")
    for r in results:
        print(f"  • {r}\n")

if __name__ == "__main__":
    asyncio.run(main())
```

**Run:**

```bash
pip install cognee python-dotenv
# Create .env with your API keys
python main.py
```

---

## 🔧 Troubleshooting Quick Fix

| Problem           | Solution                                           |
| ----------------- | -------------------------------------------------- |
| `No results`      | Try `SearchType.CHUNKS` or increase `top_k`        |
| `API Key error`   | Check `.env` file, use `load_dotenv()`             |
| `Out of memory`   | Reduce `chunk_size` or `chunks_per_batch`          |
| `Slow processing` | Increase `chunks_per_batch` or use background mode |
| `Empty database`  | Check `cognify()` completed successfully           |
| `File not found`  | Use absolute paths or `file:///` URLs              |

---

## 📊 Performance Tips

```python
# Fast processing
await cognee.add(data, data_per_batch=100)  # Larger batches
await cognee.cognify(
    chunk_size=1024,           # Larger chunks
    chunks_per_batch=100,      # Larger batches
    incremental_loading=True   # Skip processed items
)

# Memory efficient
await cognee.add(data, data_per_batch=5)    # Smaller batches
await cognee.cognify(
    chunk_size=256,            # Smaller chunks
    chunks_per_batch=10,       # Smaller batches
    run_in_background=True     # Don't wait
)
```

---

## 🎓 Key Terms Dictionary

| Term                | Definition                                              |
| ------------------- | ------------------------------------------------------- |
| **Dataset**         | Collection of documents/text grouped together           |
| **Chunk**           | Small piece of text (512-2048 tokens typical)           |
| **Entity**          | Key concept/person/place extracted from text            |
| **Relationship**    | Connection between entities                             |
| **Embedding**       | Vector representation of text (768-4096 numbers)        |
| **Knowledge Graph** | Network of entities & relationships                     |
| **RAG**             | Retrieval-Augmented Generation (retrieve then generate) |
| **Ontology**        | Schema defining entity/relationship types               |
| **Pipeline**        | Sequence of processing tasks                            |

---

## 💡 Advanced Features

### Temporal Graphs (Events over time)

```python
await cognee.cognify(temporal_cognify=True)
```

### Custom Embedding Models

```python
# OpenAI
EMBEDDING_PROVIDER="openai"
EMBEDDING_MODEL="text-embedding-3-large"

# Anthropic
EMBEDDING_PROVIDER="anthropic"
EMBEDDING_MODEL="claude-3-opus"
```

### Graph Queries (Cypher)

```python
cypher = "MATCH (a)-[r]->(b) RETURN a, r, b"
results = await cognee.search(
    query_text=cypher,
    query_type=SearchType.CYPHER
)
```

### Combined Context Search

```python
await cognee.search(
    query_text="question",
    use_combined_context=True,  # Graph + Vector search
    wide_search_top_k=100       # Consider more candidates
)
```

---

## 📈 When to Use What

### Use `ADD` when:

- Adding new documents
- Updating datasets
- Ingesting new data sources

### Use `COGNIFY` when:

- First time processing
- Need to update knowledge graph
- Added significant new data

### Use `SEARCH` with:

- **GRAPH_COMPLETION:** Complex questions, analysis
- **RAG_COMPLETION:** Fact retrieval, citations needed
- **CHUNKS:** Finding specific passages
- **SUMMARIES:** Quick overviews
- **CODE:** Code analysis
- **CYPHER:** Advanced graph queries

---

## 🎯 Real-World Examples

### Document Q&A System

```python
# 1. Add docs
await cognee.add([
    "/path/to/file1.pdf",
    "/path/to/file2.pdf"
])

# 2. Build graph
await cognee.cognify()

# 3. Answer questions
results = await cognee.search("Extract key points")
```

### Research Paper Analysis

```python
await cognee.add("data/research_papers/")
await cognee.cognify()

results = await cognee.search(
    "What are the novel contributions?",
    top_k=10
)
```

### Code Understanding

```python
await cognee.add("src/")  # Add code directory
await cognee.cognify()

results = await cognee.search(
    "Find authentication functions",
    query_type=SearchType.CODE
)
```

### Multi-Source Knowledge Base

```python
# Mix sources
await cognee.add([
    "Direct text content",
    "/local/file.pdf",
    "https://website.com",
    "s3://bucket/document.json"
])
await cognee.cognify()
```

---

## 🛡️ Best Practices

✅ **DO:**

- Use `.env` for sensitive keys
- Call `load_dotenv()` at startup
- Use `incremental_loading=True` for updates
- Start with `GRAPH_COMPLETION` search
- Use appropriate `chunk_size` for your domain
- Monitor `run_info` for errors

❌ **DON'T:**

- Hardcode API keys
- Use `prune_data()` in production
- Process entire datasets without batching
- Ignore error messages from `run_info`
- Mix different LLM providers in same pipeline
- Change chunk_size mid-processing

---

## 📞 Resources

- **Official Docs:** GitHub/README in cognee package
- **Issues:** Check error details in run_info
- **Debugging:** Use `LOG_LEVEL="DEBUG"` in .env
- **Examples:** See COGNEE_PRACTICAL_GUIDE.md

---

**Last Updated:** December 27, 2025
**Cognee Version:** 0.7.0+
**LLM:** Gemini (configurable)
