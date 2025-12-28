# 🔬 COGNEE - THỰC HÀNH & VÍ DỤ NÂNG CAO

## 📑 Danh Sách Nội Dung

1. [Setup Hoàn Chỉnh](#setup-hoàn-chỉnh)
2. [Ví Dụ Cơ Bản](#ví-dụ-cơ-bản)
3. [Xử Lý Files Nâng Cao](#xử-lý-files-nâng-cao)
4. [Custom Embeddings & Models](#custom-embeddings--models)
5. [Advanced Search Techniques](#advanced-search-techniques)
6. [Graph Traversal & Queries](#graph-traversal--queries)
7. [Performance Tuning](#performance-tuning)
8. [Troubleshooting](#troubleshooting)

---

## 🛠️ Setup Hoàn Chỉnh

### File `.env` - Cấu Hình Đầy Đủ

```env
# ===== LLM Configuration (Gemini) =====
LLM_PROVIDER="gemini"
LLM_MODEL="gemini/gemini-flash-latest"
LLM_API_KEY="AIzaSyC1qRaYEjwTZBBl7GU4gf3RrizRGDdEnBk"

# ===== Embedding Configuration =====
EMBEDDING_PROVIDER="gemini"
EMBEDDING_MODEL="gemini/text-embedding-004"
EMBEDDING_API_KEY="AIzaSyC1qRaYEjwTZBBl7GU4gf3RrizRGDdEnBk"

# ===== Vector Database (Default: LanceDB) =====
VECTOR_DB_PROVIDER="lancedb"
# VECTOR_DB_PROVIDER="chromadb"  # Alternative
# VECTOR_DB_PROVIDER="pgvector"  # For PostgreSQL

# ===== Graph Database (Default: Kuzu) =====
GRAPH_DATABASE_PROVIDER="kuzu"
# GRAPH_DATABASE_PROVIDER="neo4j"  # Alternative
# GRAPH_DATABASE_URL="bolt://localhost:7687"
# GRAPH_DATABASE_USERNAME="neo4j"
# GRAPH_DATABASE_PASSWORD="password"

# ===== Relational Database (Default: SQLite) =====
# Default uses SQLite, can customize:
# DATABASE_URL="postgresql://user:pass@localhost/cognee"

# ===== Storage Configuration =====
# Local filesystem (default)
STORAGE_BACKEND="local"
# For S3:
# STORAGE_BACKEND="s3"
# STORAGE_BUCKET_NAME="my-bucket"
# AWS_ACCESS_KEY_ID="key"
# AWS_SECRET_ACCESS_KEY="secret"
# AWS_REGION="us-east-1"

# ===== Monitoring (Optional) =====
LANGFUSE_PUBLIC_KEY="pk_..."
LANGFUSE_SECRET_KEY="sk_..."
LANGFUSE_HOST="https://us.langfuse.com"

# ===== Logging =====
LOG_LEVEL="INFO"  # DEBUG, INFO, WARNING, ERROR
COGNEE_LOGS_DIR=".cognee_logs"

# ===== User Configuration =====
DEFAULT_USER_EMAIL="default@example.com"
DEFAULT_USER_PASSWORD="secure_password_123"

# ===== Rate Limiting (Optional) =====
LLM_RATE_LIMIT_ENABLED=false
LLM_RATE_LIMIT_REQUESTS=60
LLM_RATE_LIMIT_INTERVAL=60

# ===== Advanced Features =====
ENABLE_CACHING=true
CACHE_BACKEND="redis"  # or "memory"
REDIS_URL="redis://localhost:6379"
```

### Project Structure

```
cogneeDemo/
├── .env                           # Configuration (IMPORTANT!)
├── .gitignore                     # Add .env to git ignore
├── requirements.txt               # Dependencies
├── main.py                        # Entry point
├── COGNEE_ARCHITECTURE.md         # Documentation
├── examples/
│   ├── basic_usage.py
│   ├── advanced_search.py
│   ├── custom_ontology.py
│   └── multi_dataset.py
├── data/
│   └── documents/                 # Your data files
├── logs/
│   └── cognee.log
└── .cognee_system/                # System state (auto-created)
    └── ...cache & metadata
```

### Install Requirements

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# Activate (Linux/Mac)
source venv/bin/activate

# Install packages
pip install cognee python-dotenv

# Optional for advanced features
pip install redis langfuse  # Monitoring
pip install neo4j pinecone   # Alternative databases
pip install playwright        # Web scraping
pip install pdf2image pytesseract  # PDF & OCR
```

---

## 📝 Ví Dụ Cơ Bản

### Example 1: Simple Text Processing

```python
# examples/basic_usage.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def basic_example():
    """Process single text document"""

    # 1. Clean slate
    print("🧹 Pruning data...")
    await cognee.prune.prune_data()
    await cognee.prune.prune_system(metadata=True)

    # 2. Add text data
    print("📝 Adding data...")
    text = """
    Machine Learning is a subset of Artificial Intelligence.
    It focuses on training models using data.
    Deep Learning is a subset of Machine Learning using neural networks.
    Natural Language Processing is used for text analysis.
    """

    await cognee.add(
        data=text,
        dataset_name="ml_concepts"
    )

    # 3. Build knowledge graph
    print("🧠 Building knowledge graph...")
    await cognee.cognify(datasets=["ml_concepts"])

    # 4. Search
    print("🔍 Searching...")
    results = await cognee.search(
        query_text="What is Machine Learning?",
        query_type=cognee.SearchType.GRAPH_COMPLETION
    )

    print("\n✅ Results:")
    for result in results:
        print(f"  • {result}")

if __name__ == "__main__":
    asyncio.run(basic_example())
```

**Run:** `python examples/basic_usage.py`

### Example 2: Multiple Documents

```python
# examples/multi_document.py
import cognee
import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

async def multi_document_example():
    """Process multiple documents"""

    await cognee.prune.prune_data()

    # Create sample files
    docs = {
        "ai_basics.txt": "Artificial Intelligence (AI) enables computers to perform tasks...",
        "ml_intro.txt": "Machine Learning (ML) is a field of AI focused on data...",
        "dl_overview.txt": "Deep Learning (DL) uses artificial neural networks..."
    }

    Path("data/documents").mkdir(parents=True, exist_ok=True)

    for filename, content in docs.items():
        filepath = f"data/documents/{filename}"
        with open(filepath, "w") as f:
            f.write(content)

    # Add all documents
    print("📁 Adding documents from directory...")
    await cognee.add(
        data="data/documents/",
        dataset_name="ai_knowledge"
    )

    # Process
    print("⚙️ Processing...")
    await cognee.cognify(datasets=["ai_knowledge"])

    # Multiple searches
    queries = [
        "What is Machine Learning?",
        "How does Deep Learning work?",
        "Explain the relationship between AI and ML",
    ]

    print("\n🔍 Search Results:\n")
    for query in queries:
        print(f"Q: {query}")
        results = await cognee.search(
            query_text=query,
            query_type=cognee.SearchType.GRAPH_COMPLETION,
            top_k=5
        )
        for i, result in enumerate(results, 1):
            print(f"  [{i}] {result}\n")

if __name__ == "__main__":
    asyncio.run(multi_document_example())
```

### Example 3: Different Search Types

```python
# examples/search_comparison.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def search_types_comparison():
    """Compare different search methods"""

    # Setup
    text = """
    Python is a programming language. It's used for data science,
    web development, and automation. NumPy is a library for numerical computing.
    Pandas is used for data manipulation. Django is a web framework.
    """

    await cognee.prune.prune_data()
    await cognee.add(text, dataset_name="python_knowledge")
    await cognee.cognify(datasets=["python_knowledge"])

    query = "What libraries are used in Python?"

    print(f"Query: {query}\n")
    print("=" * 60)

    # 1. GRAPH_COMPLETION
    print("\n1️⃣ GRAPH_COMPLETION (Graph + LLM)")
    print("-" * 60)
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.GRAPH_COMPLETION
    )
    print(f"Result: {results[0] if results else 'No results'}")

    # 2. RAG_COMPLETION
    print("\n2️⃣ RAG_COMPLETION (Retrieval + Generation)")
    print("-" * 60)
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.RAG_COMPLETION
    )
    print(f"Result: {results[0] if results else 'No results'}")

    # 3. CHUNKS (Raw text)
    print("\n3️⃣ CHUNKS (Raw text passages)")
    print("-" * 60)
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.CHUNKS,
        top_k=3
    )
    for i, chunk in enumerate(results, 1):
        print(f"[{i}] {chunk}")

    # 4. SUMMARIES
    print("\n4️⃣ SUMMARIES (Document summaries)")
    print("-" * 60)
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.SUMMARIES
    )
    for summary in results:
        print(f"• {summary}")

    # 5. FEELING_LUCKY (Auto-select)
    print("\n5️⃣ FEELING_LUCKY (Auto-select method)")
    print("-" * 60)
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.FEELING_LUCKY
    )
    print(f"Result: {results[0] if results else 'No results'}")

if __name__ == "__main__":
    asyncio.run(search_types_comparison())
```

---

## 🗂️ Xử Lý Files Nâng Cao

### Example 1: Mixed Media

```python
# examples/mixed_media_processing.py
import cognee
import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

async def mixed_media_example():
    """Process different file types"""

    await cognee.prune.prune_data()

    # Mix of different sources
    data_sources = [
        # Direct text
        "Artificial Intelligence is transforming industries.",

        # File paths (if they exist)
        # "/path/to/document.pdf",
        # "/path/to/image.png",  # Will use OCR
        # "/path/to/audio.mp3",  # Will transcribe

        # URLs
        "https://www.wikipedia.org/",  # Will be scraped

        # Relative paths
        # "file://./documents/readme.txt",
    ]

    print("📥 Adding mixed media sources...")
    await cognee.add(
        data=data_sources,
        dataset_name="mixed_media",
        preferred_loaders=["text", "pdf", "url"],  # Loaders to use
        incremental_loading=True,
        data_per_batch=5
    )

    print("⚙️ Processing...")
    await cognee.cognify(datasets=["mixed_media"])

    results = await cognee.search(
        query_text="What is AI?",
        query_type=cognee.SearchType.GRAPH_COMPLETION
    )

    print("\n✅ Results:")
    for result in results:
        print(f"  • {result}")

if __name__ == "__main__":
    asyncio.run(mixed_media_example())
```

### Example 2: Web Scraping

```python
# examples/web_scraping.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def web_scraping_example():
    """Scrape and process web content"""

    await cognee.prune.prune_data()

    # Option 1: Simple scraping
    urls = [
        "https://example.com",
        "https://docs.python.org",
    ]

    print("🌐 Scraping websites...")
    await cognee.add(
        data=urls,
        dataset_name="web_content"
    )

    # Option 2: With extraction rules (BeautifulSoup)
    extraction_rules = {
        "title": "h1",
        "content": "p",
        "links": "a[href]"
    }

    print("🔍 Scraping with extraction rules...")
    await cognee.add(
        data="https://example.com",
        dataset_name="web_content_structured",
        # extraction_rules=extraction_rules  # If using BS4 crawler
    )

    await cognee.cognify(datasets=["web_content"])

    results = await cognee.search(
        query_text="Find information about the website",
        query_type=cognee.SearchType.CHUNKS,
        top_k=10
    )

    print("\n✅ Extracted content:")
    for chunk in results:
        print(f"  • {chunk[:100]}...")

if __name__ == "__main__":
    asyncio.run(web_scraping_example())
```

---

## 🎯 Custom Embeddings & Models

### Example: Using Different LLM Providers

```python
# examples/custom_models.py
import cognee
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def custom_models_example():
    """Use different LLM/Embedding models"""

    # Different provider configurations
    configs = {
        "openai": {
            "LLM_PROVIDER": "openai",
            "LLM_MODEL": "gpt-4-turbo",
            "LLM_API_KEY": os.getenv("OPENAI_API_KEY"),
            "EMBEDDING_PROVIDER": "openai",
            "EMBEDDING_MODEL": "text-embedding-3-large",
        },
        "anthropic": {
            "LLM_PROVIDER": "anthropic",
            "LLM_MODEL": "claude-3-opus-20240229",
            "LLM_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        },
        "ollama": {
            "LLM_PROVIDER": "ollama",
            "LLM_MODEL": "mistral",
            # Local installation needed
        },
    }

    # Set environment for desired provider
    selected = configs["openai"]  # Change as needed

    for key, value in selected.items():
        if value:
            os.environ[key] = value

    await cognee.prune.prune_data()

    text = "Sample content for processing"

    await cognee.add(text, dataset_name="custom_model_test")
    await cognee.cognify(datasets=["custom_model_test"])

    results = await cognee.search(
        query_text="What's the content about?",
        query_type=cognee.SearchType.GRAPH_COMPLETION
    )

    print(f"Using: {os.getenv('LLM_PROVIDER')} - {os.getenv('LLM_MODEL')}")
    print(f"Result: {results[0] if results else 'No results'}")

if __name__ == "__main__":
    asyncio.run(custom_models_example())
```

---

## 🔍 Advanced Search Techniques

### Example 1: Hybrid Search

```python
# examples/hybrid_search.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def hybrid_search_example():
    """Combine graph and vector search"""

    text = """
    Machine Learning algorithms include supervised learning,
    unsupervised learning, and reinforcement learning.
    Neural networks are inspired by biological neurons.
    CNNs are used for image processing.
    RNNs are used for sequence processing.
    """

    await cognee.prune.prune_data()
    await cognee.add(text, dataset_name="ml_algorithms")
    await cognee.cognify(datasets=["ml_algorithms"])

    query = "Types of machine learning algorithms"

    # Standard search
    print("1. Standard GRAPH_COMPLETION:")
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        top_k=5
    )
    print(f"  Results: {len(results)} found")

    # Combined context
    print("\n2. Combined Context (Graph + Chunks):")
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        use_combined_context=True,  # Enable hybrid
        top_k=10,
        wide_search_top_k=100
    )
    print(f"  Results: {len(results)} found")

    # Context only (no LLM generation)
    print("\n3. Context Only (retrieve without generating):")
    results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        only_context=True  # Return context, don't generate
    )
    print(f"  Raw context: {results}")

if __name__ == "__main__":
    asyncio.run(hybrid_search_example())
```

### Example 2: Entity-Specific Search

```python
# examples/entity_search.py
import cognee
import asyncio
from cognee.modules.engine.models.node_set import NodeSet
from dotenv import load_dotenv

load_dotenv()

async def entity_search_example():
    """Search specific entity types"""

    text = """
    Albert Einstein was a physicist at Princeton.
    Marie Curie discovered radium.
    Stephen Hawking studied black holes.
    """

    await cognee.prune.prune_data()
    await cognee.add(text, dataset_name="scientists")
    await cognee.cognify(datasets=["scientists"])

    # Search within specific node type
    results = await cognee.search(
        query_text="Scientists and their discoveries",
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        node_type=NodeSet,  # Can specify custom node type
        node_name=["Person", "Scientist"],  # Filter by name
        top_k=5
    )

    print("Entity-specific search results:")
    for result in results:
        print(f"  • {result}")

if __name__ == "__main__":
    asyncio.run(entity_search_example())
```

---

## 📊 Graph Traversal & Queries

### Example 1: Direct Cypher Queries

```python
# examples/cypher_queries.py
import cognee
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def cypher_queries_example():
    """Direct graph database queries"""

    text = """
    Alice works at Google. Bob works at Facebook. Charlie works at Google.
    Google is a tech company. Facebook is a tech company.
    Alice is a software engineer. Bob is a product manager.
    """

    await cognee.prune.prune_data()
    await cognee.add(text, dataset_name="company_structure")
    await cognee.cognify(datasets=["company_structure"])

    # Query 1: Find all people
    cypher1 = "MATCH (person:Person) RETURN person"

    # Query 2: Find work relationships
    cypher2 = "MATCH (person)-[:works_at]->(company) RETURN person, company"

    # Query 3: Find companies with multiple employees
    cypher3 = """
    MATCH (company)<-[:works_at]-(person)
    WITH company, COUNT(person) as employee_count
    WHERE employee_count > 1
    RETURN company, employee_count
    """

    print("Running Cypher queries...\n")

    for i, cypher in enumerate([cypher1, cypher2, cypher3], 1):
        print(f"Query {i}:")
        results = await cognee.search(
            query_text=cypher,
            query_type=cognee.SearchType.CYPHER
        )
        print(f"  Results: {results}\n")

if __name__ == "__main__":
    asyncio.run(cypher_queries_example())
```

---

## ⚡ Performance Tuning

### Example: Optimization Strategies

```python
# examples/performance_optimization.py
import cognee
import asyncio
from cognee.modules.chunking.LangchainChunker import LangchainChunker
from cognee.modules.chunking.TextChunker import TextChunker
from dotenv import load_dotenv
import time

load_dotenv()

async def performance_optimization_example():
    """Optimize for large datasets"""

    await cognee.prune.prune_data()

    # Large content
    large_text = ("Machine learning is powerful. " * 1000)

    # ========== Strategy 1: Chunking ==========
    print("Testing different chunk strategies...\n")

    start = time.time()
    await cognee.add(large_text, dataset_name="test_textchunker")
    t1 = time.time() - start

    start = time.time()
    await cognee.cognify(
        datasets=["test_textchunker"],
        chunker=TextChunker,  # Default
        chunk_size=512,  # Smaller chunks
        chunks_per_batch=30  # Batch processing
    )
    t2 = time.time() - start

    print(f"TextChunker (512 tokens): {t1:.2f}s add + {t2:.2f}s cognify")

    # ========== Strategy 2: Batch Optimization ==========
    print("\nOptimizing batch sizes...\n")

    await cognee.prune.prune_data()

    # Large batch
    start = time.time()
    await cognee.add(
        large_text,
        dataset_name="batch_large",
        data_per_batch=100  # Large batch
    )
    t_large = time.time() - start

    # Small batch
    await cognee.prune.prune_data()
    start = time.time()
    await cognee.add(
        large_text,
        dataset_name="batch_small",
        data_per_batch=5  # Small batch
    )
    t_small = time.time() - start

    print(f"Large batch (100): {t_large:.2f}s")
    print(f"Small batch (5): {t_small:.2f}s")

    # ========== Strategy 3: Incremental Loading ==========
    print("\nIncremental loading benefits...\n")

    await cognee.prune.prune_data()

    # First run - full processing
    start = time.time()
    await cognee.add(large_text, dataset_name="incremental")
    t_full_add = time.time() - start

    start = time.time()
    await cognee.cognify(
        datasets=["incremental"],
        incremental_loading=True
    )
    t_full_cognify = time.time() - start

    # Update - incremental only
    start = time.time()
    await cognee.add(
        "New content.",
        dataset_name="incremental",
        incremental_loading=True  # Skip already processed
    )
    t_incr_add = time.time() - start

    print(f"First run (full): {t_full_add:.2f}s add + {t_full_cognify:.2f}s cognify")
    print(f"Update (incremental): {t_incr_add:.2f}s (much faster!)")

    # ========== Strategy 4: Background Processing ==========
    print("\nBackground processing...\n")

    await cognee.prune.prune_data()

    # Non-blocking
    start = time.time()
    run_info = await cognee.cognify(
        datasets=["batch_large"],
        run_in_background=True  # Returns immediately
    )
    t_bg = time.time() - start

    print(f"Background cognify (returns immediately): {t_bg:.4f}s")
    print(f"Pipeline ID: {run_info.pipeline_run_id}")
    print("(Processing continues in background)")

if __name__ == "__main__":
    asyncio.run(performance_optimization_example())
```

---

## 🐛 Troubleshooting

### Common Issues & Solutions

```python
# examples/troubleshooting.py
import cognee
import asyncio
from dotenv import load_dotenv
import logging

load_dotenv()

# Enable debug logging
logging.basicConfig(level=logging.DEBUG)

async def troubleshooting_guide():
    """Common issues and solutions"""

    print("=" * 60)
    print("COGNEE TROUBLESHOOTING GUIDE")
    print("=" * 60)

    # ===== Issue 1: API Key Problems =====
    print("\n❌ Issue 1: LLM_API_KEY not found")
    print("""
    Solution:
    1. Create .env file in project root
    2. Add: LLM_API_KEY="your-key-here"
    3. Run: load_dotenv() at start of your code
    4. Verify with: echo $LLM_API_KEY (in terminal)
    """)

    # ===== Issue 2: Database Connection =====
    print("\n❌ Issue 2: Can't connect to database")
    print("""
    Solution:
    1. Check if database is running
       - For Kuzu: Auto-creates local DB (no setup needed)
       - For Neo4j: Start with: docker run neo4j
       - For PostgreSQL: Ensure service is running
    2. Verify database URL in .env
    3. Check credentials are correct
    4. Try: cognee.prune.prune_system()
    """)

    # ===== Issue 3: Out of Memory =====
    print("\n❌ Issue 3: Out of memory during cognify")
    print("""
    Solution:
    1. Reduce chunk size:
       await cognee.cognify(chunk_size=256)
    2. Reduce batch size:
       await cognee.cognify(chunks_per_batch=10)
    3. Use background processing:
       await cognee.cognify(run_in_background=True)
    4. Process smaller datasets at a time
    """)

    # ===== Issue 4: Slow Processing =====
    print("\n❌ Issue 4: Processing is very slow")
    print("""
    Solution:
    1. Increase chunk batch size (if memory allows):
       await cognee.cognify(chunks_per_batch=100)
    2. Use faster embedding model:
       EMBEDDING_MODEL="text-embedding-3-small"
    3. Enable caching:
       await cognee.cognify(use_pipeline_cache=True)
    4. Use background processing for other tasks
    """)

    # ===== Issue 5: Empty Search Results =====
    print("\n❌ Issue 5: Search returns no results")
    print("""
    Solution:
    1. Verify data was added:
       datasets = await cognee.datasets.get_datasets()
       print(datasets)
    2. Verify cognify was completed:
       # Check for pipeline status
    3. Try different search type:
       # CHUNKS might work if GRAPH_COMPLETION fails
    4. Check query is relevant to your data
    5. Try: only_context=True to debug
    """)

    # ===== Issue 6: File Not Found =====
    print("\n❌ Issue 6: File path not found")
    print("""
    Solution:
    1. Use absolute paths:
       "/absolute/path/to/file.pdf"
    2. Check file exists:
       from pathlib import Path
       assert Path("file.pdf").exists()
    3. Use file URLs:
       "file:///absolute/path/to/file.pdf"
    4. Check file permissions
    5. For S3, ensure credentials are set
    """)

    # ===== Debugging Tips =====
    print("\n🔧 Debugging Tips:")
    print("""
    1. Enable verbose logging:
       LOG_LEVEL="DEBUG"

    2. Use try-except blocks:
       try:
           await cognee.add(data)
       except Exception as e:
           print(f"Error: {e}")
           import traceback
           traceback.print_exc()

    3. Check pipeline run info:
       run_info = await cognee.add(data)
       print(run_info)
       print(f"Status: {run_info.status}")
       print(f"Errors: {run_info.error_details}")

    4. Use only_context=True:
       results = await cognee.search(
           query,
           only_context=True
       )
       print(f"Context retrieved: {results}")

    5. Reset and retry:
       await cognee.prune.prune_data()
       await cognee.prune.prune_system()
    """)

if __name__ == "__main__":
    asyncio.run(troubleshooting_guide())
```

---

## 📈 Complete Real-World Example

```python
# examples/real_world_document_analyzer.py
"""
Real-world example: Document analysis system for research papers
"""
import cognee
import asyncio
from pathlib import Path
from dotenv import load_dotenv
import json

load_dotenv()

async def document_analyzer():
    """
    Complete workflow for analyzing research documents
    """

    print("🚀 Starting Document Analysis System\n")

    # ===== Step 1: Setup =====
    print("📋 Step 1: Setup")
    print("-" * 40)

    await cognee.prune.prune_data()
    print("✓ Cleared previous data\n")

    # ===== Step 2: Prepare Documents =====
    print("📄 Step 2: Prepare Documents")
    print("-" * 40)

    sample_papers = {
        "paper_1.txt": """
        Title: Deep Learning for Image Recognition
        Authors: Smith et al., 2024

        Abstract: We present a novel CNN architecture achieving 99% accuracy
        on ImageNet. Our method uses residual connections and attention mechanisms.

        Introduction: Image recognition is a fundamental task in computer vision.
        Deep learning has revolutionized this field...

        Methods: We use a modified ResNet-152 with self-attention layers.
        The model is trained on ImageNet dataset.

        Results: Our model achieves state-of-the-art results with 99.2% accuracy.
        """,

        "paper_2.txt": """
        Title: Natural Language Processing with Transformers
        Authors: Johnson et al., 2024

        Abstract: We introduce TransformerXL, improving upon BERT architecture
        for long-range dependencies in text.

        Methods: Transformer-based approach with local attention patterns.
        Pre-trained on large corpus of text.

        Results: Outperforms BERT on 8/10 benchmark tasks.
        """
    }

    # Create sample files
    Path("data/papers").mkdir(parents=True, exist_ok=True)
    for filename, content in sample_papers.items():
        filepath = f"data/papers/{filename}"
        with open(filepath, "w") as f:
            f.write(content)

    print(f"✓ Created {len(sample_papers)} sample papers\n")

    # ===== Step 3: Ingest Documents =====
    print("📥 Step 3: Ingest Documents")
    print("-" * 40)

    run_info = await cognee.add(
        data="data/papers/",
        dataset_name="research_papers",
        incremental_loading=True,
        data_per_batch=10
    )

    print(f"✓ Documents ingested")
    print(f"  Pipeline ID: {run_info.pipeline_run_id}")
    print(f"  Status: {run_info.status}\n")

    # ===== Step 4: Build Knowledge Graph =====
    print("🧠 Step 4: Build Knowledge Graph")
    print("-" * 40)

    run_info = await cognee.cognify(
        datasets=["research_papers"],
        chunk_size=512,
        chunks_per_batch=50
    )

    print(f"✓ Knowledge graph built")
    print(f"  Processing complete\n")

    # ===== Step 5: Research Queries =====
    print("🔍 Step 5: Answer Research Questions")
    print("-" * 40)

    research_questions = [
        "What are the main techniques used in the papers?",
        "What datasets are mentioned?",
        "What are the reported performance metrics?",
        "How do the two approaches compare?",
        "What are the novel contributions?",
    ]

    results_summary = {}

    for i, question in enumerate(research_questions, 1):
        print(f"\nQ{i}: {question}")
        results = await cognee.search(
            query_text=question,
            query_type=cognee.SearchType.GRAPH_COMPLETION,
            top_k=5
        )

        answer = results[0] if results else "No answer found"
        results_summary[question] = answer
        print(f"A: {answer[:200]}...")

    # ===== Step 6: Additional Analysis =====
    print("\n\n📊 Step 6: Additional Analysis")
    print("-" * 40)

    # Get relevant chunks
    print("\nFinding technical implementations...")
    chunks = await cognee.search(
        query_text="neural networks CNN architecture",
        query_type=cognee.SearchType.CHUNKS,
        top_k=3
    )

    print(f"Found {len(chunks)} relevant passages")

    # ===== Step 7: Export Results =====
    print("\n\n💾 Step 7: Export Results")
    print("-" * 40)

    Path("output").mkdir(exist_ok=True)

    with open("output/analysis_results.json", "w") as f:
        json.dump(results_summary, f, indent=2)

    print("✓ Results exported to output/analysis_results.json\n")

    # ===== Summary =====
    print("=" * 60)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"""
    Summary:
    • Papers analyzed: {len(sample_papers)}
    • Questions answered: {len(research_questions)}
    • Results saved: output/analysis_results.json

    The knowledge graph is ready for further queries!
    """)

if __name__ == "__main__":
    asyncio.run(document_analyzer())
```

---

## 📚 Referensi Cepat

### API Cheat Sheet

```python
# Add data
await cognee.add(data, dataset_name="name", incremental_loading=True)

# Process
await cognee.cognify(datasets=["name"], chunk_size=512)

# Search
await cognee.search(query_text="query", query_type=SearchType.GRAPH_COMPLETION)

# Delete
await cognee.delete(dataset_ids=[uuid])

# Update
await cognee.update(document_id, new_content)

# Manage datasets
datasets = await cognee.datasets.get_datasets()
await cognee.datasets.delete_dataset(dataset_id)

# Cleanup
await cognee.prune.prune_data()
await cognee.prune.prune_system()

# Search types
SearchType.GRAPH_COMPLETION   # Full graph + LLM
SearchType.RAG_COMPLETION     # Chunks + LLM
SearchType.CHUNKS             # Raw text
SearchType.SUMMARIES          # Summaries
SearchType.CODE               # Code-specific
SearchType.CYPHER             # Graph queries
SearchType.FEELING_LUCKY      # Auto-select
SearchType.CHUNKS_LEXICAL     # Lexical search
```

---

**Tạo:** December 27, 2025
**Framework:** Cognee AI
