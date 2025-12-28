# 🛠️ COGNEE DEVELOPER GUIDE - CODE SERIES

## 📑 MỤC LỤC

1. [Setup & Initialization](#setup--initialization)
2. [Data Ingestion - ADD](#data-ingestion---add)
3. [Knowledge Graph Building - COGNIFY](#knowledge-graph-building---cognify)
4. [Search & Query - SEARCH](#search--query---search)
5. [User & Authentication](#user--authentication)
6. [Dataset Management](#dataset-management)
7. [Permission & Access Control](#permission--access-control)
8. [Custom DataPoints](#custom-datapoints)
9. [Advanced Pipeline](#advanced-pipeline)
10. [Error Handling & Debugging](#error-handling--debugging)
11. [Production Best Practices](#production-best-practices)

---

## 🚀 Setup & Initialization

### 1.1 Basic Setup

```python
# requirements.txt
cognee>=0.14.0
python-dotenv>=1.0.0
ollama>=0.1.0  # If using Ollama
```

```python
# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Cognee Configuration
COGNEE_CONFIG = {
    # LLM Configuration
    "LLM_ENDPOINT": os.getenv("LLM_ENDPOINT", "http://localhost:8317/v1"),
    "LLM_MODEL": os.getenv("LLM_MODEL", "mistral"),
    "LLM_API_KEY": os.getenv("LLM_API_KEY", "sk-dummy-key"),
    "LLM_MAX_TOKENS": int(os.getenv("LLM_MAX_TOKENS", "8192")),

    # Embeddings Configuration
    "EMBEDDINGS_ENDPOINT": os.getenv("EMBEDDINGS_ENDPOINT", "http://localhost:8317/v1"),
    "EMBEDDINGS_MODEL": os.getenv("EMBEDDINGS_MODEL", "nomic-embed-text"),
    "EMBEDDINGS_API_KEY": os.getenv("EMBEDDINGS_API_KEY", "sk-dummy-key"),

    # Database Configuration
    "GRAPH_DB_ENGINE": os.getenv("GRAPH_DB_ENGINE", "kuzu"),  # kuzu, neo4j
    "VECTOR_DB_ENGINE": os.getenv("VECTOR_DB_ENGINE", "lancedb"),  # lancedb, chroma
    "DATA_DB_ENGINE": os.getenv("DATA_DB_ENGINE", "sqlite"),  # sqlite, postgresql
    "DATA_DB_URL": os.getenv("DATA_DB_URL", "sqlite:///cognee.db"),

    # Storage
    "CHUNK_SIZE": int(os.getenv("CHUNK_SIZE", "512")),
    "OVERLAP": int(os.getenv("OVERLAP", "50")),
}
```

```python
# .env
# LLM Configuration
LLM_ENDPOINT=http://localhost:8317/v1
LLM_MODEL=mistral
LLM_API_KEY=sk-dummy-key
LLM_MAX_TOKENS=8192

# Embeddings
EMBEDDINGS_ENDPOINT=http://localhost:8317/v1
EMBEDDINGS_MODEL=nomic-embed-text
EMBEDDINGS_API_KEY=sk-dummy-key

# Databases
GRAPH_DB_ENGINE=kuzu
VECTOR_DB_ENGINE=lancedb
DATA_DB_ENGINE=sqlite
DATA_DB_URL=sqlite:///cognee.db

# Processing
CHUNK_SIZE=512
OVERLAP=50
```

### 1.2 Initialize Cognee

```python
# main.py
import asyncio
import cognee
from dotenv import load_dotenv
from config import COGNEE_CONFIG

async def initialize_cognee():
    """Initialize Cognee with configuration"""

    load_dotenv()

    # Configure Cognee
    cognee_config = cognee.CogneeConfig()
    cognee_config.llm.endpoint = COGNEE_CONFIG["LLM_ENDPOINT"]
    cognee_config.llm.model = COGNEE_CONFIG["LLM_MODEL"]
    cognee_config.llm.api_key = COGNEE_CONFIG["LLM_API_KEY"]

    cognee_config.embeddings.endpoint = COGNEE_CONFIG["EMBEDDINGS_ENDPOINT"]
    cognee_config.embeddings.model = COGNEE_CONFIG["EMBEDDINGS_MODEL"]
    cognee_config.embeddings.api_key = COGNEE_CONFIG["EMBEDDINGS_API_KEY"]

    cognee_config.graph_database.engine = COGNEE_CONFIG["GRAPH_DB_ENGINE"]
    cognee_config.vector_database.engine = COGNEE_CONFIG["VECTOR_DB_ENGINE"]
    cognee_config.data_database.url = COGNEE_CONFIG["DATA_DB_URL"]

    # Apply configuration
    await cognee.config.initialize(cognee_config)

    return cognee_config

# Run initialization
if __name__ == "__main__":
    config = asyncio.run(initialize_cognee())
    print("✅ Cognee initialized successfully")
```

---

## 📥 Data Ingestion - ADD

### 2.1 Add Text Data

```python
# add_text.py
import asyncio
import cognee
from pathlib import Path

async def add_text_data():
    """Add simple text data"""

    documents = [
        "Python is a high-level programming language.",
        "Machine Learning uses data to make predictions.",
        "Artificial Intelligence is transforming industries."
    ]

    # Add to Cognee
    add_run = await cognee.add(
        data=documents,
        dataset_name="text_knowledge",
        run_in_background=False
    )

    print(f"Status: {add_run.status}")
    print(f"Dataset ID: {add_run.dataset_id}")
    print(f"Processed items: {add_run.total_items}")

    return add_run

asyncio.run(add_text_data())
```

### 2.2 Add from Files

```python
# add_files.py
import asyncio
import cognee
from pathlib import Path

async def add_files_data():
    """Add data from files"""

    # File paths
    files = [
        "data/document1.pdf",
        "data/document2.txt",
        "data/document3.docx",
        "data/report.xlsx"
    ]

    # Add files
    add_run = await cognee.add(
        data=files,
        dataset_name="file_documents",
        run_in_background=False,
        data_per_batch=5
    )

    print(f"Added {add_run.total_items} files")
    return add_run

# Or add from directory
async def add_directory():
    """Add all files from directory"""

    data_dir = "data/"

    add_run = await cognee.add(
        data=data_dir,  # Directory path
        dataset_name="all_documents",
        run_in_background=False
    )

    print(f"Processed directory: {data_dir}")
    return add_run

asyncio.run(add_directory())
```

### 2.3 Add from URLs

```python
# add_urls.py
import asyncio
import cognee

async def add_urls():
    """Add data from web URLs"""

    urls = [
        "https://en.wikipedia.org/wiki/Machine_learning",
        "https://en.wikipedia.org/wiki/Artificial_intelligence",
        "https://en.wikipedia.org/wiki/Natural_language_processing"
    ]

    add_run = await cognee.add(
        data=urls,
        dataset_name="web_knowledge",
        run_in_background=False
    )

    print(f"Added {len(urls)} web pages")
    return add_run

asyncio.run(add_urls())
```

### 2.4 Incremental Loading

```python
# add_incremental.py
import asyncio
import cognee
from datetime import datetime

async def incremental_add():
    """Add data incrementally"""

    # First batch
    batch1 = [
        "First document about AI",
        "Second document about ML"
    ]

    run1 = await cognee.add(
        data=batch1,
        dataset_name="incremental_data",
        incremental_loading=True  # Don't replace existing
    )
    print(f"Batch 1: {run1.total_items} items")

    # Second batch (adds to existing)
    batch2 = [
        "Third document about NLP",
        "Fourth document about CV"
    ]

    run2 = await cognee.add(
        data=batch2,
        dataset_name="incremental_data",
        incremental_loading=True  # Add to existing
    )
    print(f"Batch 2: {run2.total_items} items")

    # Check dataset
    datasets = await cognee.datasets.get_datasets()
    for ds in datasets:
        if ds.name == "incremental_data":
            print(f"Total items in dataset: {ds.total_items}")

asyncio.run(incremental_add())
```

### 2.5 Custom Data Loading

```python
# add_custom.py
import asyncio
import cognee
from typing import List, Dict

class CustomDataLoader:
    """Custom data loader for specific format"""

    def __init__(self, data_source):
        self.data_source = data_source

    async def load_json_data(self) -> List[str]:
        """Load from JSON"""
        import json

        with open(self.data_source, 'r') as f:
            data = json.load(f)

        # Extract texts
        texts = []
        for item in data:
            if isinstance(item, dict):
                text = f"{item.get('title', '')}: {item.get('content', '')}"
            else:
                text = str(item)
            texts.append(text)

        return texts

    async def load_csv_data(self) -> List[str]:
        """Load from CSV"""
        import csv

        texts = []
        with open(self.data_source, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                text = " | ".join([f"{k}: {v}" for k, v in row.items()])
                texts.append(text)

        return texts

    async def load_database_data(self, query: str) -> List[str]:
        """Load from database"""
        import sqlite3

        conn = sqlite3.connect(self.data_source)
        cursor = conn.cursor()
        cursor.execute(query)

        texts = []
        for row in cursor.fetchall():
            text = " | ".join(str(cell) for cell in row)
            texts.append(text)

        conn.close()
        return texts

async def add_custom_data():
    """Add custom formatted data"""

    # Load JSON
    loader = CustomDataLoader("data/documents.json")
    texts = await loader.load_json_data()

    add_run = await cognee.add(
        data=texts,
        dataset_name="custom_data",
        run_in_background=False
    )

    print(f"Added {add_run.total_items} items from custom source")

asyncio.run(add_custom_data())
```

---

## 🧠 Knowledge Graph Building - COGNIFY

### 3.1 Basic Cognify

```python
# cognify_basic.py
import asyncio
import cognee

async def basic_cognify():
    """Build knowledge graph from existing dataset"""

    # Cognify dataset
    cognify_run = await cognee.cognify(
        datasets=["text_knowledge"],  # Dataset name
        run_in_background=False,
        chunk_size=512,
        chunks_per_batch=50
    )

    print(f"Cognify Status: {cognify_run.status}")
    print(f"Entities extracted: {cognify_run.entity_count}")
    print(f"Relationships: {cognify_run.relationship_count}")

    return cognify_run

asyncio.run(basic_cognify())
```

### 3.2 Cognify with Multiple Datasets

```python
# cognify_multi.py
import asyncio
import cognee

async def cognify_multiple():
    """Cognify multiple datasets"""

    datasets = [
        "text_knowledge",
        "file_documents",
        "web_knowledge"
    ]

    for dataset_name in datasets:
        print(f"Processing {dataset_name}...")

        run = await cognee.cognify(
            datasets=[dataset_name],
            chunk_size=512,
            run_in_background=False
        )

        print(f"  ✅ {run.status} - {run.entity_count} entities")

asyncio.run(cognify_multiple())
```

### 3.3 Cognify with Custom Chunk Size

```python
# cognify_chunk.py
import asyncio
import cognee

async def cognify_custom_chunks():
    """Cognify with different chunk configurations"""

    # For short documents
    run_short = await cognee.cognify(
        datasets=["text_knowledge"],
        chunk_size=256,  # Smaller chunks
        chunks_per_batch=100
    )

    # For long documents
    run_long = await cognee.cognify(
        datasets=["file_documents"],
        chunk_size=1024,  # Larger chunks
        chunks_per_batch=20
    )

    print(f"Short chunks: {run_short.entity_count} entities")
    print(f"Long chunks: {run_long.entity_count} entities")

asyncio.run(cognify_custom_chunks())
```

### 3.4 Cognify with Background Processing

```python
# cognify_background.py
import asyncio
import cognee

async def cognify_background():
    """Cognify with background processing"""

    # Start background cognify
    cognify_task = await cognee.cognify(
        datasets=["large_dataset"],
        run_in_background=True  # Non-blocking
    )

    print("Cognify started in background...")
    print(f"Task ID: {cognify_task.task_id}")

    # Do other work while processing
    for i in range(10):
        print(f"Doing other work... {i+1}/10")
        await asyncio.sleep(1)

    # Check status later
    status = await cognee.get_task_status(cognify_task.task_id)
    print(f"Task status: {status}")

asyncio.run(cognify_background())
```

### 3.5 Monitor Cognify Progress

```python
# cognify_progress.py
import asyncio
import cognee

async def cognify_with_progress():
    """Monitor cognify progress"""

    async for progress in await cognee.cognify(
        datasets=["text_knowledge"],
        yield_progress=True
    ):
        print(f"Progress: {progress.percentage}%")
        print(f"  Chunks processed: {progress.chunks_processed}")
        print(f"  Entities found: {progress.entities_found}")
        print(f"  Current step: {progress.current_step}")
        print()

asyncio.run(cognify_with_progress())
```

---

## 🔍 Search & Query - SEARCH

### 4.1 Basic Search

```python
# search_basic.py
import asyncio
import cognee

async def basic_search():
    """Simple search query"""

    results = await cognee.search(
        query_text="What is machine learning?",
        datasets=["text_knowledge"],
        top_k=5
    )

    print("Search Results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. {result[:200]}...")

asyncio.run(basic_search())
```

### 4.2 Different Search Types

```python
# search_types.py
import asyncio
import cognee

async def search_all_types():
    """Try different search types"""

    query = "Machine learning applications"
    datasets = ["text_knowledge"]

    # Type 1: RAG Completion (Semantic + LLM)
    print("=== RAG COMPLETION ===")
    rag_results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.RAG_COMPLETION,
        datasets=datasets,
        top_k=3
    )
    print(rag_results)

    # Type 2: Graph Completion (Graph + LLM)
    print("\n=== GRAPH COMPLETION ===")
    graph_results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        datasets=datasets,
        top_k=3
    )
    print(graph_results)

    # Type 3: Chunks (Raw retrieval)
    print("\n=== CHUNKS ===")
    chunk_results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.CHUNKS,
        datasets=datasets,
        top_k=5
    )
    for chunk in chunk_results:
        print(f"- {chunk[:100]}...")

    # Type 4: Summaries
    print("\n=== SUMMARIES ===")
    summary_results = await cognee.search(
        query_text=query,
        query_type=cognee.SearchType.SUMMARIES,
        datasets=datasets
    )
    print(summary_results)

asyncio.run(search_all_types())
```

### 4.3 Advanced Search with Filters

```python
# search_advanced.py
import asyncio
import cognee

async def advanced_search():
    """Search with filters and options"""

    results = await cognee.search(
        query_text="Python programming",
        datasets=["text_knowledge", "file_documents"],
        top_k=10,
        query_type=cognee.SearchType.GRAPH_COMPLETION,
        retrieval_type="hybrid",  # Combine vector + graph
        use_combined_context=True,  # Merge results
        similarity_threshold=0.7,  # Minimum similarity
        include_metadata=True,  # Include chunk metadata
        max_context_tokens=2000  # Limit context size
    )

    print(f"Found {len(results)} results")
    for result in results:
        print(f"- {result}")

asyncio.run(advanced_search())
```

### 4.4 Search with Session

```python
# search_session.py
import asyncio
import cognee
from uuid import uuid4
from cognee.context_global_variables import set_session_user_context_variable

async def search_with_session():
    """Search within user session"""

    session_id = str(uuid4())

    # Set session context
    set_session_user_context_variable(
        session_id=session_id,
        user=None,  # Default user
        dataset_ids=["text_knowledge"]
    )

    # Search 1 (uses session cache)
    results1 = await cognee.search(
        query_text="Query 1",
        session_id=session_id
    )

    # Search 2 (uses session cache)
    results2 = await cognee.search(
        query_text="Query 2",
        session_id=session_id
    )

    print("Session-based searches completed")

asyncio.run(search_with_session())
```

### 4.5 Batch Search

```python
# search_batch.py
import asyncio
import cognee

async def batch_search():
    """Search multiple queries"""

    queries = [
        "What is artificial intelligence?",
        "Explain machine learning",
        "Describe natural language processing",
        "Tell me about computer vision",
        "What is deep learning?"
    ]

    all_results = []

    for query in queries:
        print(f"Searching: {query}...")

        results = await cognee.search(
            query_text=query,
            datasets=["text_knowledge"],
            top_k=3
        )

        all_results.append({
            "query": query,
            "results": results,
            "count": len(results)
        })

    # Summary
    print("\n=== BATCH SEARCH SUMMARY ===")
    for item in all_results:
        print(f"Q: {item['query']}")
        print(f"   Found: {item['count']} results\n")

asyncio.run(batch_search())
```

---

## 👤 User & Authentication

### 5.1 Create User

```python
# user_create.py
import asyncio
from cognee.modules.users.models import User
from cognee.modules.users.methods import create_user

async def create_new_user():
    """Create new user"""

    # Method 1: Direct creation
    user = await create_user(
        email="alice@company.com",
        password="secure_password_123",
        is_active=True,
        is_verified=True
    )

    print(f"✅ User created: {user.email}")
    print(f"   ID: {user.id}")

    return user

asyncio.run(create_new_user())
```

### 5.2 Get User

```python
# user_get.py
import asyncio
from cognee.modules.users.methods import get_user, get_default_user

async def get_users():
    """Retrieve users"""

    # Get default user
    default = await get_default_user()
    print(f"Default user: {default.email}")

    # Get specific user
    user = await get_user(email="alice@company.com")
    if user:
        print(f"Found user: {user.email}")
    else:
        print("User not found")

    return default

asyncio.run(get_users())
```

### 5.3 List All Users

```python
# user_list.py
import asyncio
from cognee.modules.users.methods import list_users

async def list_all_users():
    """List all users in system"""

    users = await list_users()

    print(f"Total users: {len(users)}\n")

    for user in users:
        print(f"- {user.email}")
        print(f"  ID: {user.id}")
        print(f"  Active: {user.is_active}")
        print(f"  Verified: {user.is_verified}")
        print(f"  Roles: {len(user.roles)}")
        print()

asyncio.run(list_all_users())
```

### 5.4 Update User

```python
# user_update.py
import asyncio
from cognee.modules.users.methods import update_user

async def update_user_info():
    """Update user information"""

    updated_user = await update_user(
        email="alice@company.com",
        is_active=False,  # Disable user
        is_verified=False  # Unverify
    )

    print(f"✅ User updated: {updated_user.email}")
    print(f"   Active: {updated_user.is_active}")

asyncio.run(update_user_info())
```

### 5.5 Delete User

```python
# user_delete.py
import asyncio
from cognee.modules.users.methods import delete_user

async def delete_user_account():
    """Delete user account"""

    success = await delete_user(email="alice@company.com")

    if success:
        print("✅ User deleted successfully")
    else:
        print("❌ User deletion failed")

asyncio.run(delete_user_account())
```

---

## 📊 Dataset Management

### 6.1 Create Dataset

```python
# dataset_create.py
import asyncio
import cognee

async def create_dataset():
    """Create new dataset"""

    # Implicit creation during add
    add_run = await cognee.add(
        data=["data1", "data2"],
        dataset_name="my_dataset"
    )

    print(f"Dataset created: {add_run.dataset_id}")

    # Explicit creation
    from cognee.modules.data.methods import create_dataset as create_ds

    dataset = await create_ds(
        name="explicit_dataset",
        owner_id=None  # Default user
    )

    print(f"Created: {dataset.name}")
    return dataset

asyncio.run(create_dataset())
```

### 6.2 Get Datasets

```python
# dataset_get.py
import asyncio
import cognee

async def get_datasets():
    """Retrieve datasets"""

    # Get all datasets accessible to user
    datasets = await cognee.datasets.get_datasets()

    print(f"User's datasets ({len(datasets)}):\n")

    for ds in datasets:
        print(f"📦 {ds.name}")
        print(f"   ID: {ds.id}")
        print(f"   Owner: {ds.owner_id}")
        print(f"   Items: {ds.total_items}")
        print(f"   Created: {ds.created_at}")
        print()

asyncio.run(get_datasets())
```

### 6.3 Get Dataset Details

```python
# dataset_details.py
import asyncio
from cognee.modules.data.methods import get_dataset

async def get_dataset_details():
    """Get specific dataset information"""

    dataset = await get_dataset(name="my_dataset")

    if dataset:
        print(f"Dataset: {dataset.name}")
        print(f"ID: {dataset.id}")
        print(f"Owner: {dataset.owner_id}")
        print(f"Tenant: {dataset.tenant_id}")
        print(f"Items: {dataset.total_items}")
        print(f"Created: {dataset.created_at}")
        print(f"Updated: {dataset.updated_at}")

        # Check ACLs
        print(f"\nAccess Control ({len(dataset.acls)} rules):")
        for acl in dataset.acls:
            print(f"  - Principal: {acl.principal_id}")
            print(f"    Action: {acl.action}")
    else:
        print("Dataset not found")

asyncio.run(get_dataset_details())
```

### 6.4 List Dataset Items

```python
# dataset_items.py
import asyncio
from cognee.modules.data.methods import get_dataset_items

async def list_dataset_items():
    """List items in dataset"""

    items = await get_dataset_items(dataset_name="my_dataset", limit=20)

    print(f"Dataset items ({len(items)}):\n")

    for item in items:
        print(f"- ID: {item.id}")
        print(f"  Type: {item.item_type}")
        print(f"  Content: {item.content[:100]}...")
        print()

asyncio.run(list_dataset_items())
```

### 6.5 Update Dataset

```python
# dataset_update.py
import asyncio
from cognee.modules.data.methods import update_dataset

async def update_dataset_info():
    """Update dataset metadata"""

    updated = await update_dataset(
        dataset_id="dataset-uuid-here",
        name="updated_name",
        metadata={"description": "New description"}
    )

    print(f"✅ Updated: {updated.name}")

asyncio.run(update_dataset_info())
```

### 6.6 Delete Dataset

```python
# dataset_delete.py
import asyncio
import cognee

async def delete_dataset():
    """Delete dataset and contents"""

    success = await cognee.delete(
        dataset_ids=["dataset-uuid"],
        delete_documents=True  # Also delete documents
    )

    if success:
        print("✅ Dataset deleted")
    else:
        print("❌ Deletion failed")

asyncio.run(delete_dataset())
```

---

## 🔐 Permission & Access Control

### 7.1 Grant Permission

```python
# permission_grant.py
import asyncio
from cognee.modules.users.permissions.methods import give_permission_on_dataset

async def grant_permission():
    """Grant user permission to dataset"""

    from cognee.modules.users.methods import get_user
    from cognee.modules.data.methods import get_dataset

    # Get user and dataset
    user = await get_user(email="bob@company.com")
    dataset = await get_dataset(name="my_dataset")

    # Grant read permission
    await give_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="read"  # Can search only
    )

    print(f"✅ Granted 'read' to {user.email}")

    # Grant write permission
    await give_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="write"  # Can add/modify
    )

    print(f"✅ Granted 'write' to {user.email}")

asyncio.run(grant_permission())
```

### 7.2 Check Permission

```python
# permission_check.py
import asyncio
from cognee.modules.users.permissions.methods import (
    check_permission_on_dataset,
    has_permission
)

async def check_permissions():
    """Check user permissions"""

    from cognee.modules.users.methods import get_user
    from cognee.modules.data.methods import get_dataset

    user = await get_user(email="bob@company.com")
    dataset = await get_dataset(name="my_dataset")

    # Check specific permission
    can_read = await check_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="read"
    )

    can_write = await check_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="write"
    )

    print(f"Can read: {can_read}")
    print(f"Can write: {can_write}")

    # Check if has any permission
    has_access = await has_permission(user, dataset)
    print(f"Has access: {has_access}")

asyncio.run(check_permissions())
```

### 7.3 Get User's Datasets

```python
# permission_user_datasets.py
import asyncio
from cognee.modules.users.permissions.methods import (
    get_specific_user_permission_datasets
)

async def get_user_accessible_datasets():
    """Get all datasets user can access"""

    from cognee.modules.users.methods import get_user

    user = await get_user(email="bob@company.com")

    # Get datasets user can read
    read_datasets = await get_specific_user_permission_datasets(
        principal_id=user.id,
        action="read"
    )

    # Get datasets user can write
    write_datasets = await get_specific_user_permission_datasets(
        principal_id=user.id,
        action="write"
    )

    print(f"Can read ({len(read_datasets)}):")
    for ds in read_datasets:
        print(f"  - {ds.name}")

    print(f"\nCan write ({len(write_datasets)}):")
    for ds in write_datasets:
        print(f"  - {ds.name}")

asyncio.run(get_user_accessible_datasets())
```

### 7.4 Revoke Permission

```python
# permission_revoke.py
import asyncio
from cognee.modules.users.permissions.methods import revoke_permission_on_dataset

async def revoke_permission():
    """Remove user permission from dataset"""

    from cognee.modules.users.methods import get_user
    from cognee.modules.data.methods import get_dataset

    user = await get_user(email="bob@company.com")
    dataset = await get_dataset(name="my_dataset")

    # Revoke read permission
    await revoke_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="read"
    )

    print(f"✅ Revoked 'read' from {user.email}")

asyncio.run(revoke_permission())
```

### 7.5 Multi-User Access Scenario

```python
# permission_scenario.py
import asyncio
from cognee.modules.users.methods import get_user, create_user
from cognee.modules.data.methods import get_dataset
from cognee.modules.users.permissions.methods import (
    give_permission_on_dataset,
    check_permission_on_dataset
)
import cognee

async def multi_user_scenario():
    """Multi-user access scenario"""

    # Create users
    alice = await create_user(email="alice@company.com")
    bob = await create_user(email="bob@company.com")
    charlie = await create_user(email="charlie@company.com")

    # Alice adds data
    add_run = await cognee.add(
        data=["Company data..."],
        dataset_name="company_data",
        user=alice
    )
    dataset = await get_dataset(name="company_data")

    print(f"Alice created dataset: {dataset.id}")

    # Alice grants Bob read-only
    await give_permission_on_dataset(
        principal_id=bob.id,
        dataset_id=dataset.id,
        action="read"
    )
    print("✅ Alice granted Bob read access")

    # Alice grants Charlie read+write
    await give_permission_on_dataset(
        principal_id=charlie.id,
        dataset_id=dataset.id,
        action="read"
    )
    await give_permission_on_dataset(
        principal_id=charlie.id,
        dataset_id=dataset.id,
        action="write"
    )
    print("✅ Alice granted Charlie read+write access")

    # Bob tries to search (allowed)
    results = await cognee.search(
        query_text="company data",
        user=bob
    )
    print(f"Bob search: {len(results)} results found")

    # Bob tries to add (will fail)
    try:
        await cognee.add(
            data=["Bob's data"],
            dataset_name="company_data",
            user=bob
        )
        print("Bob added data (shouldn't happen)")
    except PermissionError:
        print("❌ Bob denied write access (expected)")

    # Charlie can search
    results = await cognee.search(
        query_text="company data",
        user=charlie
    )
    print(f"Charlie search: {len(results)} results found")

    # Charlie can add
    add_run = await cognee.add(
        data=["Charlie's addition"],
        dataset_name="company_data",
        user=charlie
    )
    print(f"✅ Charlie added data: {add_run.total_items} items")

asyncio.run(multi_user_scenario())
```

---

## 🎨 Custom DataPoints

### 8.1 Create Custom DataPoint

```python
# custom_datapoint.py
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID, uuid4
from cognee.shared.data_models import DataPoint

class ResearchPaper(DataPoint):
    """Custom DataPoint for research papers"""

    id: UUID = Field(default_factory=uuid4)
    title: str
    abstract: str
    authors: List[str]
    year: int
    citations: int
    doi: Optional[str] = None

    metadata: dict = {
        "index_fields": ["title", "abstract"],  # These will be embedded
        "type": "research_paper"
    }

class BlogPost(DataPoint):
    """Custom DataPoint for blog posts"""

    id: UUID = Field(default_factory=uuid4)
    title: str
    content: str
    author: str
    category: str
    tags: List[str] = []

    metadata: dict = {
        "index_fields": ["title", "content"],
        "type": "blog_post"
    }

class Product(DataPoint):
    """Custom DataPoint for products"""

    id: UUID = Field(default_factory=uuid4)
    name: str
    description: str
    price: float
    category: str
    features: List[str]

    metadata: dict = {
        "index_fields": ["name", "description", "features"],
        "type": "product"
    }
```

### 8.2 Use Custom DataPoints

```python
# use_custom_datapoint.py
import asyncio
import cognee
from custom_datapoint import ResearchPaper, BlogPost
from uuid import uuid4

async def use_custom_datapoints():
    """Use custom DataPoint types"""

    # Create custom datapoints
    papers = [
        ResearchPaper(
            id=uuid4(),
            title="Deep Learning Fundamentals",
            abstract="An overview of deep learning...",
            authors=["John Doe", "Jane Smith"],
            year=2023,
            citations=150
        ),
        ResearchPaper(
            id=uuid4(),
            title="Transformer Architecture",
            abstract="Understanding transformers...",
            authors=["Alice Johnson"],
            year=2024,
            citations=500
        )
    ]

    # Add custom datapoints
    from cognee.tasks.storage import add_data_points

    results = await add_data_points(papers)
    print(f"Added {len(results)} papers to graph")

    # Search custom datapoints
    results = await cognee.search(
        query_text="deep learning",
        top_k=5
    )
    print(f"Found {len(results)} results")

asyncio.run(use_custom_datapoints())
```

### 8.3 DataPoint with Relationships

```python
# datapoint_relationships.py
from pydantic import BaseModel, Field
from typing import Optional, List
from uuid import UUID, uuid4
from cognee.shared.data_models import DataPoint

class Author(DataPoint):
    """Author DataPoint"""
    id: UUID = Field(default_factory=uuid4)
    name: str
    bio: str

    metadata: dict = {"index_fields": ["name", "bio"]}

class Publication(DataPoint):
    """Publication with references"""
    id: UUID = Field(default_factory=uuid4)
    title: str
    content: str
    author_id: UUID  # Reference to Author
    related_publications: List[UUID] = []  # References to other publications

    metadata: dict = {"index_fields": ["title", "content"]}

# Usage
async def create_with_relationships():
    from cognee.tasks.storage import add_data_points

    author = Author(
        id=uuid4(),
        name="Albert Einstein",
        bio="Theoretical physicist..."
    )

    pub = Publication(
        id=uuid4(),
        title="Theory of Relativity",
        content="...",
        author_id=author.id
    )

    await add_data_points([author, pub])
```

---

## 🚀 Advanced Pipeline

### 9.1 Custom Task Pipeline

```python
# advanced_pipeline.py
import asyncio
from cognee.modules.pipelines import Task, run_pipeline
from cognee.shared.data_models import DataPoint
from uuid import uuid4
from typing import List

# Define tasks
async def validate_data(documents: List[str]):
    """Validate input documents"""
    validated = []
    for doc in documents:
        if len(doc.strip()) > 10:  # Minimum length
            validated.append(doc)
    yield validated

async def enrich_data(documents: List[str]):
    """Add metadata to documents"""
    enriched = []
    for i, doc in enumerate(documents):
        enriched_doc = f"[{i+1}] {doc}"
        enriched.append(enriched_doc)
    yield enriched

async def extract_entities(documents: List[str]):
    """Extract entities (custom logic)"""
    entities = []
    for doc in documents:
        # Simple entity extraction
        words = doc.split()
        if len(words) > 3:
            entities.append({
                "text": doc,
                "entity_count": len(words) // 3
            })
    yield entities

async def run_custom_pipeline():
    """Run custom pipeline"""

    tasks = [
        Task(validate_data, task_config={"batch_size": 10}),
        Task(enrich_data, task_config={"batch_size": 10}),
        Task(extract_entities, task_config={"batch_size": 5}),
    ]

    documents = [
        "This is the first document about AI",
        "Second document about machine learning",
        "Deep learning with neural networks"
    ]

    # Run pipeline
    async for run_info in run_pipeline(
        tasks=tasks,
        data=documents,
        datasets=["custom_pipeline"],
        pipeline_name="extraction_pipeline"
    ):
        print(f"Status: {run_info.status}")
        print(f"Progress: {run_info.progress}")

asyncio.run(run_custom_pipeline())
```

### 9.2 Pipeline with Error Handling

```python
# pipeline_error_handling.py
import asyncio
from cognee.modules.pipelines import Task, run_pipeline
from typing import List

async def task_with_validation(documents: List[str]):
    """Task with error handling"""
    for doc in documents:
        try:
            # Process document
            if not doc:
                raise ValueError("Empty document")

            result = {"processed": doc, "status": "ok"}
            yield result
        except Exception as e:
            # Handle error
            yield {"processed": doc, "status": "error", "error": str(e)}

async def error_handling_pipeline():
    """Pipeline with error handling"""

    tasks = [
        Task(task_with_validation, task_config={"batch_size": 5}),
    ]

    documents = [
        "Valid document",
        "",  # Invalid
        "Another valid",
        None,  # Invalid
        "Final document"
    ]

    async for run_info in run_pipeline(
        tasks=tasks,
        data=documents,
        datasets=["error_test"],
        continue_on_error=True  # Continue despite errors
    ):
        if run_info.has_errors:
            print(f"⚠️ Errors: {run_info.error_count}")
            for error in run_info.errors:
                print(f"  - {error}")

asyncio.run(error_handling_pipeline())
```

---

## 🐛 Error Handling & Debugging

### 10.1 Error Handling

```python
# error_handling.py
import asyncio
import cognee
from cognee.exceptions import CogneeException

async def handle_errors():
    """Error handling examples"""

    # Handle missing dataset
    try:
        results = await cognee.search(
            query_text="query",
            datasets=["non_existent_dataset"]
        )
    except ValueError as e:
        print(f"❌ Dataset not found: {e}")

    # Handle invalid data
    try:
        await cognee.add(
            data=None,  # Invalid
            dataset_name="test"
        )
    except TypeError as e:
        print(f"❌ Invalid data: {e}")

    # Handle LLM errors
    try:
        results = await cognee.search(
            query_text="very long query " * 1000,  # Too long
            query_type=cognee.SearchType.GRAPH_COMPLETION
        )
    except RuntimeError as e:
        print(f"❌ LLM error: {e}")

    # Handle permission errors
    try:
        await cognee.add(
            data=["data"],
            dataset_name="restricted_dataset",
            user=None  # Unauthorized user
        )
    except PermissionError as e:
        print(f"❌ Permission denied: {e}")

asyncio.run(handle_errors())
```

### 10.2 Debugging & Logging

```python
# debugging.py
import asyncio
import logging
import cognee

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

async def debug_operations():
    """Debugging with logging"""

    logger.info("Starting cognee operations")

    try:
        # Log add operation
        logger.debug("Adding data to dataset...")
        add_run = await cognee.add(
            data=["test data"],
            dataset_name="debug_test"
        )
        logger.info(f"Add completed: {add_run.status}")

        # Log search operation
        logger.debug("Searching database...")
        results = await cognee.search(
            query_text="test query",
            datasets=["debug_test"]
        )
        logger.info(f"Search found {len(results)} results")

    except Exception as e:
        logger.error(f"Operation failed: {e}", exc_info=True)

asyncio.run(debug_operations())
```

### 10.3 Status Checking

```python
# status_check.py
import asyncio
import cognee

async def check_status():
    """Check system status"""

    # Check database connectivity
    try:
        await cognee.health_check()
        print("✅ System healthy")
    except Exception as e:
        print(f"❌ System error: {e}")

    # Check datasets
    datasets = await cognee.datasets.get_datasets()
    print(f"📊 Datasets: {len(datasets)}")

    # Check users
    from cognee.modules.users.methods import list_users
    users = await list_users()
    print(f"👥 Users: {len(users)}")

    # Check LLM connection
    try:
        # Simple query to test LLM
        result = await cognee.search(
            query_text="test",
            datasets=[]
        )
        print("✅ LLM connected")
    except Exception as e:
        print(f"❌ LLM error: {e}")

asyncio.run(check_status())
```

---

## 📦 Production Best Practices

### 11.1 Configuration Management

```python
# production_config.py
import os
from typing import Dict
from pydantic import BaseSettings

class CogneeSettings(BaseSettings):
    """Production settings"""

    # LLM
    llm_endpoint: str = "http://localhost:8317/v1"
    llm_model: str = "mistral"
    llm_api_key: str = ""
    llm_max_tokens: int = 8192
    llm_temperature: float = 0.7

    # Embeddings
    embeddings_endpoint: str = "http://localhost:8317/v1"
    embeddings_model: str = "nomic-embed-text"
    embeddings_api_key: str = ""

    # Database
    graph_db_engine: str = "kuzu"
    vector_db_engine: str = "lancedb"
    data_db_engine: str = "sqlite"
    data_db_url: str = "sqlite:///cognee.db"

    # Processing
    chunk_size: int = 512
    overlap: int = 50
    batch_size: int = 20

    # Cache
    enable_cache: bool = True
    cache_ttl: int = 3600  # 1 hour

    # Monitoring
    enable_logging: bool = True
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False

# Usage
settings = CogneeSettings()

print(f"LLM: {settings.llm_endpoint}")
print(f"Database: {settings.data_db_url}")
```

### 11.2 Connection Pooling

```python
# connection_pooling.py
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

async def create_db_pool():
    """Create database connection pool"""

    # Async engine with pooling
    engine = create_async_engine(
        "sqlite+aiosqlite:///cognee.db",
        echo=False,
        pool_size=20,           # Max connections
        max_overflow=10,        # Overflow connections
        pool_pre_ping=True,     # Verify connections
        pool_recycle=3600       # Recycle after 1 hour
    )

    async_session = sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    return engine, async_session

# Usage
async def db_operations():
    engine, async_session = await create_db_pool()

    async with async_session() as session:
        # Perform operations
        pass

    await engine.dispose()
```

### 11.3 Batch Processing

```python
# batch_processing.py
import asyncio
from typing import List
import cognee

async def process_large_dataset():
    """Efficiently process large dataset"""

    documents = load_large_dataset()  # 1M+ documents
    batch_size = 100

    for i in range(0, len(documents), batch_size):
        batch = documents[i:i + batch_size]

        print(f"Processing batch {i // batch_size + 1}...")

        # Add batch
        add_run = await cognee.add(
            data=batch,
            dataset_name="large_dataset",
            incremental_loading=True,
            data_per_batch=20
        )

        # Wait before next batch (rate limiting)
        await asyncio.sleep(1)

        print(f"  ✅ {add_run.total_items} items")

def load_large_dataset() -> List[str]:
    """Load documents from source"""
    # Implement based on your source
    pass

asyncio.run(process_large_dataset())
```

### 11.4 Resource Cleanup

```python
# resource_cleanup.py
import asyncio
import cognee
from contextlib import asynccontextmanager

@asynccontextmanager
async def cognee_session():
    """Context manager for Cognee operations"""

    try:
        # Initialize
        await cognee.init()
        yield cognee
    finally:
        # Cleanup
        await cognee.cleanup()

async def main():
    """Use context manager"""

    async with cognee_session() as cog:
        # Perform operations
        add_run = await cog.add(
            data=["test"],
            dataset_name="test"
        )
        print(f"✅ Completed: {add_run.status}")

asyncio.run(main())
```

### 11.5 Monitoring & Metrics

```python
# monitoring.py
import time
import asyncio
from functools import wraps
from datetime import datetime

class MetricsCollector:
    """Collect performance metrics"""

    def __init__(self):
        self.metrics = {
            "add_operations": [],
            "search_operations": [],
            "cognify_operations": []
        }

    def track_operation(self, operation_type: str):
        """Decorator to track operations"""
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = await func(*args, **kwargs)
                    duration = time.time() - start_time
                    self.metrics[f"{operation_type}_operations"].append({
                        "timestamp": datetime.now(),
                        "duration": duration,
                        "status": "success"
                    })
                    return result
                except Exception as e:
                    duration = time.time() - start_time
                    self.metrics[f"{operation_type}_operations"].append({
                        "timestamp": datetime.now(),
                        "duration": duration,
                        "status": "error",
                        "error": str(e)
                    })
                    raise
            return wrapper
        return decorator

    def get_report(self) -> dict:
        """Generate metrics report"""
        report = {}
        for op_type, operations in self.metrics.items():
            if operations:
                durations = [op["duration"] for op in operations]
                report[op_type] = {
                    "count": len(operations),
                    "avg_duration": sum(durations) / len(durations),
                    "min_duration": min(durations),
                    "max_duration": max(durations),
                    "errors": sum(1 for op in operations if op["status"] == "error")
                }
        return report

# Usage
metrics = MetricsCollector()

@metrics.track_operation("add")
async def add_with_tracking(data, dataset):
    import cognee
    return await cognee.add(data, dataset_name=dataset)

@metrics.track_operation("search")
async def search_with_tracking(query, datasets):
    import cognee
    return await cognee.search(query_text=query, datasets=datasets)

async def main():
    await add_with_tracking(["data"], "test_dataset")
    await search_with_tracking("test", ["test_dataset"])

    print("\n=== PERFORMANCE METRICS ===")
    report = metrics.get_report()
    for op_type, stats in report.items():
        print(f"\n{op_type}:")
        for key, value in stats.items():
            print(f"  {key}: {value}")

asyncio.run(main())
```

---

## 📋 Quick Reference - Common Operations

```python
# quick_reference.py
import asyncio
import cognee

# ===== SETUP =====
async def setup():
    """Initialize Cognee"""
    load_dotenv()
    await cognee.init()

# ===== ADD DATA =====
async def add_data():
    """Add data"""
    return await cognee.add(data=["docs"], dataset_name="dataset")

# ===== BUILD GRAPH =====
async def build_graph():
    """Build knowledge graph"""
    return await cognee.cognify(datasets=["dataset"])

# ===== SEARCH =====
async def search_data():
    """Search data"""
    return await cognee.search(query_text="query", datasets=["dataset"])

# ===== MANAGE USERS =====
async def manage_users():
    """User management"""
    from cognee.modules.users.methods import create_user, get_user

    user = await create_user(email="user@example.com")
    user = await get_user(email="user@example.com")
    return user

# ===== MANAGE DATASETS =====
async def manage_datasets():
    """Dataset management"""
    datasets = await cognee.datasets.get_datasets()
    return datasets

# ===== PERMISSIONS =====
async def manage_permissions():
    """Permission management"""
    from cognee.modules.users.permissions.methods import (
        give_permission_on_dataset,
        check_permission_on_dataset
    )

    await give_permission_on_dataset(principal_id, dataset_id, "read")
    can_read = await check_permission_on_dataset(principal_id, dataset_id, "read")
    return can_read

# ===== CLEANUP =====
async def cleanup():
    """Cleanup"""
    await cognee.delete(dataset_ids=[dataset_id])
    await cognee.prune.prune_system(metadata=True)

# ===== RUN ALL =====
async def main():
    await setup()
    add_result = await add_data()
    graph_result = await build_graph()
    search_result = await search_data()
    await cleanup()

asyncio.run(main())
```

---

## 🎯 Complete Working Example

```python
# complete_example.py
import asyncio
import cognee
from dotenv import load_dotenv

async def complete_workflow():
    """Complete end-to-end workflow"""

    print("=" * 50)
    print("COGNEE COMPLETE WORKFLOW")
    print("=" * 50)

    # ===== PHASE 1: INITIALIZATION =====
    print("\n1️⃣ INITIALIZING...")
    load_dotenv()

    # ===== PHASE 2: ADD DATA =====
    print("2️⃣ ADDING DATA...")

    documents = [
        "Artificial Intelligence is transforming technology.",
        "Machine Learning is a subset of AI.",
        "Deep Learning uses neural networks.",
        "Natural Language Processing handles text.",
        "Computer Vision processes images."
    ]

    add_run = await cognee.add(
        data=documents,
        dataset_name="ai_knowledge",
        run_in_background=False
    )
    print(f"   ✅ Added {add_run.total_items} documents")

    # ===== PHASE 3: BUILD GRAPH =====
    print("3️⃣ BUILDING KNOWLEDGE GRAPH...")

    cognify_run = await cognee.cognify(
        datasets=["ai_knowledge"],
        run_in_background=False
    )
    print(f"   ✅ Graph built: {cognify_run.entity_count} entities")

    # ===== PHASE 4: SEARCH =====
    print("4️⃣ SEARCHING...")

    queries = [
        "What is machine learning?",
        "How does deep learning work?",
        "Tell me about NLP"
    ]

    for query in queries:
        results = await cognee.search(
            query_text=query,
            datasets=["ai_knowledge"],
            top_k=3
        )
        print(f"   Q: {query}")
        print(f"   Found: {len(results)} results")

    # ===== PHASE 5: USER MANAGEMENT =====
    print("5️⃣ USER MANAGEMENT...")

    from cognee.modules.users.methods import create_user

    user = await create_user(email="dev@example.com")
    print(f"   ✅ Created user: {user.email}")

    # ===== PHASE 6: PERMISSIONS =====
    print("6️⃣ SETTING PERMISSIONS...")

    from cognee.modules.users.permissions.methods import give_permission_on_dataset
    from cognee.modules.data.methods import get_dataset

    dataset = await get_dataset(name="ai_knowledge")
    await give_permission_on_dataset(
        principal_id=user.id,
        dataset_id=dataset.id,
        action="read"
    )
    print(f"   ✅ Granted user access")

    # ===== PHASE 7: CLEANUP =====
    print("7️⃣ CLEANUP...")

    await cognee.prune.prune_system(metadata=True)
    print("   ✅ System cleaned")

    print("\n" + "=" * 50)
    print("✅ WORKFLOW COMPLETED")
    print("=" * 50)

# Run
if __name__ == "__main__":
    asyncio.run(complete_workflow())
```

---

**Tạo:** December 28, 2025
**Loại:** Developer Guide - Practical Code Series
**Dùng Cho:** Developers working with Cognee library
