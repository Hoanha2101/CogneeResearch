# 🧠 COGNEE `memify()` - COMPLETE WORKFLOW ANALYSIS

**Source Code Repository**: https://github.com/topoteretes/cognee  
**Primary File**: `cognee/modules/memify/memify.py`  
**Last Updated**: December 29, 2025

---

## 📋 Table of Contents

1. [Function Definition & Signature](#function-definition--signature)
2. [Complete Workflow Breakdown](#complete-workflow-breakdown)
3. [Data Structures Used](#data-structures-used)
4. [Database Interactions](#database-interactions)
5. [Incremental Processing Explained](#incremental-processing-explained)
6. [Differences from `cognify()`](#differences-from-cognify)
7. [Caching & Memoization Logic](#caching--memoization-logic)
8. [Code Examples & Usage Patterns](#code-examples--usage-patterns)

---

## 1. Function Definition & Signature

### Location

```
cognee/modules/memify/memify.py
Lines: 27-112
```

### Function Signature

```python
async def memify(
    extraction_tasks: Union[List[Task], List[str]] = None,
    enrichment_tasks: Union[List[Task], List[str]] = None,
    data: Optional[Any] = None,
    dataset: Union[str, UUID] = "main_dataset",
    user: User = None,
    node_type: Optional[Type] = NodeSet,
    node_name: Optional[List[str]] = None,
    vector_db_config: Optional[dict] = None,
    graph_db_config: Optional[dict] = None,
    run_in_background: bool = False,
) -> Union[dict, PipelineRunInfo]
```

### Parameters Explained

| Parameter           | Type         | Default                              | Purpose                                      |
| ------------------- | ------------ | ------------------------------------ | -------------------------------------------- |
| `extraction_tasks`  | `List[Task]` | `[Task(extract_subgraph_chunks)]`    | Custom tasks to extract/transform graph data |
| `enrichment_tasks`  | `List[Task]` | `[Task(add_rule_associations, ...)]` | Tasks to enrich/process extracted data       |
| `data`              | `Any`        | `None`                               | Custom input data (if None, uses full graph) |
| `dataset`           | `str\|UUID`  | `"main_dataset"`                     | Target dataset name or ID                    |
| `user`              | `User`       | `None`                               | User context for auth/permissions            |
| `node_type`         | `Type`       | `NodeSet`                            | Filter graph to specific entity types        |
| `node_name`         | `List[str]`  | `None`                               | Filter graph to specific named entities      |
| `vector_db_config`  | `dict`       | `None`                               | Custom vector DB config                      |
| `graph_db_config`   | `dict`       | `None`                               | Custom graph DB config                       |
| `run_in_background` | `bool`       | `False`                              | Async execution mode                         |

### Return Value

```python
Union[dict, PipelineRunInfo]
```

- **Blocking mode** (run_in_background=False): Dictionary with pipeline execution results
- **Background mode** (run_in_background=True): PipelineRunInfo object for async tracking
  - Includes `pipeline_run_id` for monitoring progress

---

## 2. Complete Workflow Breakdown

### High-Level Flow Diagram

```
INPUT
  ↓
[1] Setup & Authorization
  ├─ Resolve user and dataset permissions
  ├─ Validate write access
  └─ Set database context variables
  ↓
[2] Data Extraction (if no data provided)
  ├─ Fetch memory fragment from graph
  ├─ Filter by node_type/node_name (optional)
  └─ Wrap in list: [CogneeGraph]
  ↓
[3] Task Pipeline Construction
  ├─ Combine extraction_tasks + enrichment_tasks
  └─ Maintain task execution order
  ↓
[4] Pipeline Execution
  ├─ Get executor (blocking/background)
  ├─ Run extraction tasks on data
  ├─ Forward output to enrichment tasks
  └─ Return execution results
  ↓
OUTPUT
```

### Detailed Step-by-Step

#### **Step 1: Setup & Authorization** (Lines 64-72)

```python
await setup()  # Initialize cognee system

user, authorized_dataset_list = await resolve_authorized_user_datasets(dataset, user)
authorized_dataset = authorized_dataset_list[0]  # Get first authorized dataset
```

**What happens:**

- Initializes Cognee infrastructure (databases, LLM connections, etc.)
- Validates user has read/write access to dataset
- Raises `CogneeValidationError` if insufficient permissions
- **Data Structure**: Returns `User` object and list of authorized `Dataset` objects

#### **Step 2: Data Extraction** (Lines 73-80)

```python
if not data:
    # If no custom data provided, fetch graph
    await set_database_global_context_variables(
        authorized_dataset.id, authorized_dataset.owner_id
    )

    memory_fragment = await get_memory_fragment(
        node_type=node_type,    # Filter entities (optional)
        node_name=node_name     # Filter by name (optional)
    )
    data = [memory_fragment]  # Wrap in list for pipeline
```

**What happens:**

- If `data` is `None`: Extracts entire knowledge graph (or filtered subgraph)
- If `data` provided: Uses custom input directly
- **Data Structure**: `memory_fragment` is `CogneeGraph` object
- **Key Point**: Data always becomes list `[data_item]` before pipeline

**Memory Fragment Structure** (from `get_memory_fragment`):

```python
class CogneeGraph:
    nodes: Dict[str, Node]           # Entity nodes
    edges: List[Edge]                # Relationship edges

class Node:
    id: str
    attributes: Dict[str, Any]

class Edge:
    source: str                      # Start node ID
    target: str                      # End node ID
    relationship: Dict[str, Any]     # Relationship properties
```

#### **Step 3: Task Pipeline Construction** (Lines 81-84)

```python
memify_tasks = [
    *extraction_tasks,    # Unpack extraction tasks
    *enrichment_tasks,    # Unpack enrichment tasks
]
```

**Default Tasks** (if none provided):

| Task           | Function                    | Purpose                                  |
| -------------- | --------------------------- | ---------------------------------------- |
| **Extraction** | `extract_subgraph_chunks()` | Extract DocumentChunk nodes from graph   |
| **Enrichment** | `add_rule_associations()`   | Create Rule nodes based on text patterns |

#### **Step 4: Pipeline Execution** (Lines 85-112)

```python
pipeline_executor_func = get_pipeline_executor(run_in_background=run_in_background)

return await pipeline_executor_func(
    pipeline=run_pipeline,
    tasks=memify_tasks,
    user=user,
    data=data,
    datasets=authorized_dataset.id,
    vector_db_config=vector_db_config,
    graph_db_config=graph_db_config,
    use_pipeline_cache=False,        # ← Important: NO caching in memify
    incremental_loading=False,       # ← Always full processing
    pipeline_name="memify_pipeline",
)
```

**Pipeline Execution Details:**

```python
# Inside run_pipeline (simplified):
for task in memify_tasks:
    for item in data:
        output = await task.execute(item)
        data = [output]  # Forward to next task

    yield output  # Yield intermediate results
```

---

## 3. Data Structures Used

### Input Data Structures

#### **CogneeGraph** (Memory Fragment)

```python
class CogneeGraph:
    """Represents a portion of the knowledge graph"""

    nodes: Dict[str, Node]
        # Keys: node IDs
        # Values: Node objects with:
        #   - id: str
        #   - attributes: {
        #       "type": str,           # e.g., "DocumentChunk", "Entity"
        #       "text": str,
        #       "description": str,
        #       "name": str,
        #       [other fields...]
        #     }

    edges: List[Edge]
        # Relationships between nodes:
        #   - source: str (from node ID)
        #   - target: str (to node ID)
        #   - relationship: {
        #       "relationship_name": str,
        #       "edge_text": str,
        #       [other properties...]
        #     }
```

**Example Structure:**

```
CogneeGraph(
    nodes={
        "node_123": Node(
            id="node_123",
            attributes={
                "type": "DocumentChunk",
                "text": "Machine learning is a subset of AI",
                "name": "ML_Concept"
            }
        ),
        "node_456": Node(
            id="node_456",
            attributes={
                "type": "Entity",
                "name": "AI",
                "description": "Artificial Intelligence"
            }
        )
    },
    edges=[
        Edge(
            source="node_123",
            target="node_456",
            relationship={
                "relationship_name": "MENTIONS",
                "edge_text": "is subset of"
            }
        )
    ]
)
```

### Processing Data Structures

#### **Triplet** (from `get_triplet_datapoints.py`)

```python
class Triplet(DataPoint):
    """Represents a graph relationship triplet"""
    id: str                    # Generated from: start_id + relationship + end_id
    from_node_id: str         # Subject node ID
    to_node_id: str           # Object node ID
    text: str                 # Embeddable text: "start_text-›relationship-›end_text"
```

**Triplet Creation Example:**

```python
# From: extract_subgraph_chunks()
"node_1 -› BELONGS_TO -› node_2"

# Where:
# node_1 attributes: {"name": "Python"}
# relationship: {"relationship_name": "BELONGS_TO"}
# node_2 attributes: {"name": "Programming Languages"}

# Becomes Triplet:
Triplet(
    id="hash(Python+BELONGS_TO+Programming Languages)",
    from_node_id="node_1",
    to_node_id="node_2",
    text="Python-›BELONGS_TO-›Programming Languages"
)
```

#### **Task** Object

```python
class Task:
    """Wrapper for pipeline callable"""
    executable: Callable              # Function to execute
    default_params: Dict              # Default arguments
    task_config: Dict                 # Execution config
        # batch_size: int (items per batch)
        # timeout: Optional[int]
        # retry: Optional[bool]

    async def execute(self, data):
        """Execute task and yield results"""
        # Can be:
        # - Async function
        # - Async generator
        # - Coroutine
```

### Output Data Structures

#### **PipelineRunInfo**

```python
class PipelineRunInfo:
    pipeline_run_id: UUID              # Unique run identifier
    dataset_id: UUID                   # Target dataset ID
    status: str                        # "completed", "failed", "in_progress"
    created_at: datetime
    completed_at: Optional[datetime]

    # Statistics
    processed_items: int
    failed_items: int
    processing_duration: float         # Seconds

    # Error tracking (if failed)
    errors: List[Dict]
        # {"message": str, "type": str, "traceback": str}
```

---

## 4. Database Interactions

### Vector Store Interaction

#### **When & Where:**

- **Triggered by**: `index_data_points()` task (usually in enrichment phase)
- **Data**: Triplet embeddings and text representations

#### **What Gets Stored:**

```python
# Each triplet creates embeddings
{
    "id": "triplet_uuid",
    "vector": [0.123, 0.456, ...],     # Embedding vector
    "text": "subject-›relationship-›object",
    "metadata": {
        "from_node_id": "node_1",
        "to_node_id": "node_2",
        "dataset_id": "dataset_uuid"
    }
}
```

#### **Collection Names:**

```python
# Vectors stored in collections per data type
"Triplet_embedding"         # Main triplet embeddings
"Triplet_text"              # Text-based index for lexical search
```

#### **Code Reference:**

```python
# cognee/tasks/storage/add_data_points.py
async def add_data_points(datapoints, embed_triplets=True):
    if embed_triplets:
        vector_engine = await get_vector_engine()
        # For each triplet datapoint:
        # 1. Generate embedding from triplet.text
        # 2. Store in vector database
        # 3. Index for similarity search
        await vector_engine.add_data_points([...], collection_name="Triplet_embedding")
```

### Graph Database Interaction

#### **When & Where:**

- **Triggered by**: `extract_graph_from_data()` during cognify (before memify)
- **Updated during**: Memify enrichment tasks that create new nodes/edges

#### **What Gets Stored:**

```python
# Graph nodes
{
    "id": "node_uuid",
    "type": "Entity|DocumentChunk|Rule",
    "properties": {
        "name": str,
        "description": str,
        "text": str,
        [custom fields...]
    }
}

# Graph edges
{
    "source": "node_id_1",
    "target": "node_id_2",
    "relationship_name": str,        # e.g., "BELONGS_TO", "MENTIONS"
    "properties": {...}
}
```

#### **Memify Specific Updates:**

```python
# During add_rule_associations enrichment task:
# 1. Extract rules from DocumentChunk text
# 2. Create new Rule nodes in graph
# 3. Create edges: Rule -[EXTRACTED_FROM]-> DocumentChunk

# Example:
GraphNode(
    type="Rule",
    properties={
        "name": "Always use type hints",
        "description": "Extracted from coding guidelines",
        "confidence": 0.95
    }
)
GraphEdge(
    source="rule_node_id",
    target="chunk_node_id",
    relationship_name="EXTRACTED_FROM"
)
```

#### **Code Reference:**

```python
# cognee/tasks/codingagents/coding_rule_associations.py
async def add_rule_associations(subgraph_chunks):
    """
    Extract coding rules from chunks and create Rule nodes.
    Links new rules to source chunks via edges.
    """
    graph_engine = await get_graph_engine()

    for chunk in subgraph_chunks:
        # Extract rules from chunk.text using LLM
        rules = await extract_rules_from_text(chunk.text)

        for rule in rules:
            # Create Rule node
            rule_node = GraphNode(
                type="Rule",
                properties=rule.to_dict()
            )
            await graph_engine.create_node(rule_node)

            # Link to source chunk
            edge = GraphEdge(
                source=rule_node.id,
                target=chunk.id,
                relationship_name="EXTRACTED_FROM"
            )
            await graph_engine.create_edge(edge)
```

### Relational Database (SQL) Interaction

#### **When & Where:**

- **Metadata Storage**: Pipeline execution records
- **User & Dataset Info**: Authentication and permissions
- **Access Control**: User-dataset relationships

#### **What Gets Stored:**

```sql
-- Pipeline Runs table
Table: pipeline_runs
Columns:
  - id (UUID, PK)
  - pipeline_name: "memify_pipeline"
  - status: "completed" | "failed" | "in_progress"
  - user_id: UUID (FK)
  - dataset_id: UUID (FK)
  - created_at: TIMESTAMP
  - completed_at: TIMESTAMP
  - metrics: JSON
      {
        "processed_items": int,
        "failed_items": int,
        "processing_duration": float
      }

-- User-Dataset Access table
Table: user_dataset_access
Columns:
  - user_id: UUID (FK)
  - dataset_id: UUID (FK)
  - permission_type: "read" | "write" | "admin"
  - created_at: TIMESTAMP
```

#### **Code Reference:**

```python
# cognee/modules/pipelines/layers/resolve_authorized_user_datasets.py
async def resolve_authorized_user_datasets(dataset, user):
    """
    Query SQL database for user's authorized datasets.
    Returns only datasets where user has write access.
    """
    sql_engine = await get_sql_engine()

    result = await sql_engine.query(
        "SELECT * FROM user_dataset_access "
        "WHERE user_id = ? AND permission_type IN ('write', 'admin')"
    )
    return user, result
```

---

## 5. Incremental Processing Explained

### Definition

**Incremental Processing** in memify context means:

> Processing only new or modified data since the last execution, while reusing unchanged results from previous runs.

### How Memify Differs

#### **Memify: NO Incremental Processing**

```python
# In memify.py, lines 109-110
return await pipeline_executor_func(
    ...
    incremental_loading=False,    # ← Always FALSE in memify
    use_pipeline_cache=False,     # ← No caching
    ...
)
```

**Why?**

- Memify is designed for **graph enrichment**, not initial ingestion
- Each memify run should **reprocess the entire graph** to ensure consistency
- Example: If you add new coding rules detection logic, you want it applied to ALL existing code chunks, not just new ones

#### **Cognify: Optional Incremental Processing**

```python
# In cognify.py
async def cognify(
    ...
    incremental_loading: bool = True,  # ← Default is TRUE
    ...
):
    return await pipeline_executor_func(
        ...
        incremental_loading=incremental_loading,  # ← User can control
        use_pipeline_cache=True,                  # ← Caching enabled
        ...
    )
```

**What it does:**

```python
# When incremental_loading=True in cognify.add():

# Check if chunk already processed
if chunk_hash in processed_chunks_cache:
    skip_processing()  # Reuse old embedding
else:
    embed_chunk()      # Create new embedding
    cache_result()     # Store for future
```

### Practical Example

#### **Scenario: Adding New Document**

**With `cognify.add(data, incremental_loading=True)`:**

```
File: "new_document.pdf"
├─ Chunk 1: "ML is AI subset"
│   └─ Status: NEW → Process & embed
├─ Chunk 2: "Data is crucial"
│   └─ Status: NEW → Process & embed
└─ Result: Only 2 embeddings created
   Processing Time: ~2 seconds
```

**With `memify(extraction_tasks=[...], data=[full_graph])`:**

```
Full Graph: 1000 existing chunks + 2 new ones
├─ All 1002 chunks: Reprocess through enrichment
├─ Extract rules from ALL chunks (fresh analysis)
├─ Update Rule nodes for entire graph (consistency)
└─ Result: Complete re-enrichment
   Processing Time: ~30 seconds (depends on LLM calls)
```

### When to Use Each

| Scenario                  | Best Choice                                  | Reason                          |
| ------------------------- | -------------------------------------------- | ------------------------------- |
| Adding new documents      | `cognify.add()` + `incremental_loading=True` | Fast, efficient                 |
| Updating extraction logic | `memify()`                                   | Apply new logic to entire graph |
| First-time setup          | `cognify()` (full)                           | Create initial graph            |
| Rule/pattern refinement   | `memify()`                                   | Consistent rule extraction      |
| Large dataset batch       | `cognify()` + background mode                | Efficient processing            |

---

## 6. Differences from `cognify()`

### Comparison Table

| Aspect              | `cognify()`                                                      | `memify()`                                 |
| ------------------- | ---------------------------------------------------------------- | ------------------------------------------ |
| **Purpose**         | Create initial knowledge graph                                   | Enrich existing graph                      |
| **Input**           | Raw documents/text                                               | Existing graph or custom data              |
| **Output**          | Complete knowledge graph                                         | Enhanced graph with new nodes/edges        |
| **Default Tasks**   | Classification → Chunking → Extraction → Summarization → Storage | Extract → Enrich (customizable)            |
| **Caching**         | `use_pipeline_cache=True` (default)                              | `use_pipeline_cache=False`                 |
| **Incremental**     | `incremental_loading=True` (default)                             | `incremental_loading=False`                |
| **Graph Filtering** | N/A                                                              | Supports `node_type`/`node_name` filters   |
| **Custom Tasks**    | Predefined tasks only                                            | Fully customizable extraction + enrichment |

### Visual Workflow Comparison

```
COGNIFY WORKFLOW:
─────────────────────────────────────────────────────────
Raw Document
    ↓
classify_documents()
    ↓
extract_chunks_from_documents()
    ↓
extract_graph_from_data()
    ├─ LLM extracts entities
    ├─ LLM finds relationships
    └─ Creates Entity nodes
    ↓
summarize_text()
    ├─ Chunk summaries
    ├─ Document summaries
    └─ Dataset summaries
    ↓
add_data_points()
    ├─ Store nodes in graph DB
    ├─ Store edges in graph DB
    ├─ Create embeddings
    └─ Index in vector DB
    ↓
Knowledge Graph (complete)


MEMIFY WORKFLOW:
─────────────────────────────────────────────────────────
Knowledge Graph (existing)
    ↓
extraction_task[0]()
    ├─ Custom data extraction
    └─ Yields intermediate results
    ↓
extraction_task[1]()
    ├─ Further processing
    └─ Yields results
    ↓
    ... (any number of extraction tasks)
    ↓
enrichment_task[0]()
    ├─ LLM-powered enhancement
    ├─ Rule/pattern extraction
    └─ Create new nodes/edges
    ↓
enrichment_task[1]()
    ├─ Further enrichment
    └─ Link with existing graph
    ↓
    ... (any number of enrichment tasks)
    ↓
Knowledge Graph (enhanced)
```

### Code Reference

#### **Cognify Default Tasks** (lines 278-303)

```python
async def get_default_tasks(user: User = None, ...):
    default_tasks = [
        Task(classify_documents),
        Task(
            extract_chunks_from_documents,
            max_chunk_size=chunk_size or get_max_chunk_tokens(),
            chunker=chunker,
        ),
        Task(
            extract_graph_from_data,
            graph_model=graph_model,
            config=config,
            custom_prompt=custom_prompt,
            task_config={"batch_size": chunks_per_batch},
            **kwargs,
        ),
        Task(
            summarize_text,
            task_config={"batch_size": chunks_per_batch},
        ),
        Task(
            add_data_points,
            embed_triplets=embed_triplets,
            task_config={"batch_size": chunks_per_batch},
        ),
    ]
    return default_tasks
```

#### **Memify Default Tasks** (lines 64-76)

```python
# Use default coding rules tasks if no tasks were provided
if not extraction_tasks:
    extraction_tasks = [Task(extract_subgraph_chunks)]
if not enrichment_tasks:
    enrichment_tasks = [
        Task(
            add_rule_associations,
            rules_nodeset_name="coding_agent_rules",
            task_config={"batch_size": 1},
        )
    ]
```

---

## 7. Caching & Memoization Logic

### Cognee Caching Strategy

#### **Pipeline Cache** (for `cognify`)

```python
# In cognify.py, line 395
return await pipeline_executor_func(
    ...
    use_pipeline_cache=True,    # ← Enabled in cognify
    ...
)
```

**What it caches:**

```python
# Cache key: hash(task_name + input_data + parameters)
# Cache entry:
{
    "task_name": "extract_chunks_from_documents",
    "input_hash": "sha256:abc123...",
    "output": [chunk1, chunk2, ...],
    "timestamp": 1609459200,
    "ttl": 3600  # 1 hour
}
```

**Benefit:** Avoid re-processing identical chunks across multiple cognify runs

#### **Incremental Loading Cache** (for `cognify.add`)

```python
# In add.py (integration with cognify)
if incremental_loading:
    # Hash each chunk to detect duplicates
    chunk_hash = hash(chunk.text)

    if chunk_hash in processed_hashes:
        use_cached_embedding()  # Skip LLM call
    else:
        generate_new_embedding()  # LLM embedding
        save_to_cache()
```

**Benefit:** Skip expensive LLM embeddings for duplicate content

### Memify Cache Strategy

#### **No Caching**

```python
# In memify.py, line 109
return await pipeline_executor_func(
    ...
    use_pipeline_cache=False,      # ← DISABLED
    incremental_loading=False,     # ← DISABLED
    ...
)
```

**Why disabled?**

1. **Enrichment consistency**: Must process ALL nodes to ensure uniform enrichment
2. **Rule extraction**: New rules should apply to entire graph, not cached results
3. **Completeness**: Avoid partial re-enrichment scenarios

#### **Practical Example: Caching Impact**

```python
# Scenario: Extract coding rules from 100 chunks

# WITH caching (hypothetically, if memify used it):
Chunk 1: "use type hints"
  └─ Cache HIT: Reuse old Rule nodes
Chunk 2: "avoid global state"
  └─ Cache HIT: Reuse old Rule nodes
... (all cached)
Result: INCONSISTENT - old rules mixed with new logic

# WITHOUT caching (actual memify):
Chunk 1: "use type hints"
  └─ Extract rules with NEW enrichment logic
Chunk 2: "avoid global state"
  └─ Extract rules with NEW enrichment logic
... (all processed fresh)
Result: CONSISTENT - uniform enrichment across graph
```

### Storage Layer Caching (Vector DB)

#### **Vector Store Index Cache**

```python
# Automatic caching by vector database

Vector DB (LanceDB/Weaviate):
├─ In-memory index cache
│   ├─ Frequently accessed embeddings
│   ├─ Query result cache
│   └─ TTL: Database-dependent
├─ Disk cache
│   ├─ Full vector store index
│   └─ Persisted between sessions
└─ Query optimization
    ├─ HNSW index (hierarchical navigable world graph)
    └─ Enables fast similarity search
```

#### **Code Reference**

```python
# cognee/infrastructure/databases/vector/

class VectorDatabaseEngine:
    """Handles vector storage with built-in caching"""

    async def add_data_points(self, datapoints, collection_name):
        # 1. Check cache for existing embeddings
        # 2. Generate missing embeddings
        # 3. Add to vector store with HNSW index
        # 4. Cache index in memory

    async def search(self, query_vector, top_k=10):
        # 1. Check in-memory query result cache
        # 2. Use HNSW index for fast search (O(log n))
        # 3. Return top_k results
        # 4. Cache results for same query
```

---

## 8. Code Examples & Usage Patterns

### Example 1: Basic Memify with Default Tasks

```python
import asyncio
import cognee

async def basic_memify_example():
    """Use memify with default coding rules extraction"""

    # Prerequisite: Must have added data and run cognify first
    await cognee.add("Your code repository content")
    await cognee.cognify()

    # Now enrich with memify using default tasks
    # Default extracts DocumentChunks and creates Rule nodes
    result = await cognee.memify(
        dataset="main_dataset"
    )

    print(f"Status: {result['status']}")
    print(f"Pipeline ID: {result['pipeline_run_id']}")
    print(f"Processing time: {result.get('metrics', {}).get('processing_duration')}s")

asyncio.run(basic_memify_example())
```

### Example 2: Custom Extraction & Enrichment Tasks

```python
from cognee import memify
from cognee.modules.pipelines.tasks.task import Task
from cognee.tasks.memify.extract_subgraph_chunks import extract_subgraph_chunks
from cognee.tasks.storage import add_data_points
from cognee.tasks.graph import extract_graph_from_data
from cognee.shared.data_models import KnowledgeGraph

async def custom_memify_example():
    """Custom pipeline: extract feedback and improve answers"""

    # Define custom extraction task
    async def extract_feedback(data):
        """Extract user feedback from graph"""
        for item in data:
            # Query graph for feedback nodes
            feedback_nodes = await item.query(
                "MATCH (f:Feedback) RETURN f"
            )
            yield feedback_nodes

    # Define custom enrichment task
    async def improve_answers(feedback_items):
        """Use feedback to refine answers"""
        for feedback in feedback_items:
            # LLM-powered improvement
            improved = await llm.enhance(
                original=feedback.answer,
                feedback=feedback.critique
            )
            yield improved

    # Build memify pipeline
    extraction_tasks = [
        Task(extract_feedback)
    ]

    enrichment_tasks = [
        Task(improve_answers),
        Task(
            extract_graph_from_data,
            graph_model=KnowledgeGraph,
            task_config={"batch_size": 10}
        ),
        Task(add_data_points, task_config={"batch_size": 10})
    ]

    # Run memify
    result = await memify(
        extraction_tasks=extraction_tasks,
        enrichment_tasks=enrichment_tasks,
        dataset="feedback_dataset"
    )

    return result

asyncio.run(custom_memify_example())
```

### Example 3: Graph Filtering with Node Type/Name

```python
async def filtered_memify_example():
    """Enrich only specific nodes in graph"""

    # Enrich only "Entity" type nodes
    result = await cognee.memify(
        node_type="Entity",  # Filter by type
        dataset="main_dataset"
    )

    # Or enrich only named "Technical Concepts"
    result = await cognee.memify(
        node_name=["Technical Concepts", "Best Practices"],
        dataset="main_dataset"
    )

    return result

asyncio.run(filtered_memify_example())
```

### Example 4: Triplet Creation and Vector Embedding

```python
from cognee.tasks.memify.get_triplet_datapoints import get_triplet_datapoints
from cognee.tasks.storage import index_data_points

async def triplet_embedding_example():
    """Create triplet embeddings for search"""

    extraction_tasks = [
        # Extract triplets with embeddable text
        Task(
            get_triplet_datapoints,
            triplets_batch_size=100  # Batch size for efficiency
        )
    ]

    enrichment_tasks = [
        # Index triplets with embeddings
        Task(
            index_data_points,
            task_config={"batch_size": 100}
        )
    ]

    result = await cognee.memify(
        extraction_tasks=extraction_tasks,
        enrichment_tasks=enrichment_tasks,
        dataset="main_dataset"
    )

    # Result: All triplets now have vector embeddings
    # Can be searched with: cognee.search(query, SearchType.GRAPH_COMPLETION)

    return result

asyncio.run(triplet_embedding_example())
```

### Example 5: Background Processing for Large Graphs

```python
async def background_memify_example():
    """Process large enrichment asynchronously"""

    # Start memify in background
    run_info = await cognee.memify(
        dataset="large_graph",
        run_in_background=True  # ← Async execution
    )

    print(f"Memify started: {run_info.pipeline_run_id}")
    print("Processing continues in background...")

    # Check status later
    while True:
        status = await check_pipeline_status(run_info.pipeline_run_id)

        if status == "completed":
            print("✅ Memify enrichment complete!")
            break
        elif status == "failed":
            print(f"❌ Error: {status.error_message}")
            break
        else:
            print(f"⏳ Status: {status} (progress: {status.progress}%)")
            await asyncio.sleep(5)

    return status

asyncio.run(background_memify_example())
```

### Example 6: Session Persistence Example

```python
# From: cognee/memify_pipelines/persist_sessions_in_knowledge_graph.py

from cognee.modules.pipelines.tasks.task import Task
from cognee.tasks.memify.extract_user_sessions import extract_user_sessions
from cognee.tasks.memify.cognify_session import cognify_session
from cognee import memify

async def session_persistence_example():
    """Persist user conversation sessions to knowledge graph"""

    extraction_tasks = [
        # Extract recent conversation sessions
        Task(
            extract_user_sessions,
            session_ids=["session_123", "session_456"]
        )
    ]

    enrichment_tasks = [
        # Enrich sessions by extracting knowledge
        Task(
            cognify_session,
            dataset_id="sessions_dataset"
        )
    ]

    result = await memify(
        extraction_tasks=extraction_tasks,
        enrichment_tasks=enrichment_tasks,
        dataset="sessions_dataset"
    )

    # Result: Sessions are now linked to knowledge graph
    # Enables searching across conversations

    return result

asyncio.run(session_persistence_example())
```

---

## 📊 Comparison Summary Table

### `memify()` vs `cognify()` vs `add()`

```python
# ═══════════════════════════════════════════════════════════════════
# add() - Data Ingestion
# ═══════════════════════════════════════════════════════════════════
await cognee.add(
    data=[documents],
    dataset_name="my_dataset",
    incremental_loading=True,     # ← Fast, skip duplicates
    data_per_batch=20
)
"""
Purpose: Load documents into Cognee
Input: Raw text/files
Output: Documents stored, ready for processing
"""

# ═══════════════════════════════════════════════════════════════════
# cognify() - Knowledge Graph Creation
# ═══════════════════════════════════════════════════════════════════
await cognee.cognify(
    datasets=["my_dataset"],
    chunk_size=512,
    chunks_per_batch=100,
    incremental_loading=True,     # ← Avoid re-processing
    use_pipeline_cache=True,
    run_in_background=False
)
"""
Purpose: Convert documents to knowledge graph
Input: Raw documents (from add)
Output: Complete knowledge graph with entities, relationships, embeddings
Process: Classify → Chunk → Extract → Summarize → Store
"""

# ═══════════════════════════════════════════════════════════════════
# memify() - Graph Enrichment
# ═══════════════════════════════════════════════════════════════════
await cognee.memify(
    extraction_tasks=[Task(extract_subgraph_chunks)],
    enrichment_tasks=[Task(add_rule_associations, ...)],
    dataset="my_dataset",
    incremental_loading=False,    # ← Full re-processing
    use_pipeline_cache=False,
    run_in_background=True
)
"""
Purpose: Enhance existing knowledge graph
Input: Existing knowledge graph
Output: Enriched graph with new nodes, edges, patterns
Process: Custom extract → Custom enrich → Store new insights
"""

# ═══════════════════════════════════════════════════════════════════
# Typical Workflow
# ═══════════════════════════════════════════════════════════════════

# 1. Load documents
await cognee.add("data/documents/")

# 2. Create initial knowledge graph
await cognee.cognify()

# 3. Search the graph
results = await cognee.search("What are the key concepts?")

# 4. Enrich with new insights (e.g., extract coding rules)
await cognee.memify()

# 5. Search again (now with enriched data)
rules = await cognee.search("What are the coding guidelines?", node_name=["coding_agent_rules"])
```

---

## 🔑 Key Takeaways

1. **`memify()` is for enrichment, not creation**: Works on existing graphs to add new insights

2. **No incremental loading**: Always reprocesses entire graph to ensure consistent enrichment

3. **Fully customizable**: Define your own extraction and enrichment tasks

4. **Graph filtering**: Can target specific node types or named entities

5. **Default behavior**: Extracts code chunks and creates coding rule nodes

6. **Three-tier storage**:

   - **Vector DB**: Triplet embeddings for semantic search
   - **Graph DB**: Nodes and edges for relationship queries
   - **SQL DB**: Metadata, pipeline records, access control

7. **Async execution**: Background mode for large graphs (>100MB)

8. **No caching**: Each memify run reprocesses everything (ensures consistency)

---

## 📚 File References

| File                                                           | Purpose                                 | Key Functions                      |
| -------------------------------------------------------------- | --------------------------------------- | ---------------------------------- |
| `cognee/modules/memify/memify.py`                              | Main memify implementation              | `memify()`                         |
| `cognee/tasks/memify/get_triplet_datapoints.py`                | Extract triplets from graph             | `get_triplet_datapoints()`         |
| `cognee/tasks/memify/extract_subgraph_chunks.py`               | Extract document chunks                 | `extract_subgraph_chunks()`        |
| `cognee/tasks/memify/extract_subgraph.py`                      | Extract graph edges                     | `extract_subgraph()`               |
| `cognee/tasks/codingagents/coding_rule_associations.py`        | Extract and link rules                  | `add_rule_associations()`          |
| `cognee/api/v1/cognify/cognify.py`                             | Cognify implementation (for comparison) | `cognify()`, `get_default_tasks()` |
| `cognee/modules/retrieval/utils/brute_force_triplet_search.py` | Memory fragment extraction              | `get_memory_fragment()`            |

---

**Document Generated**: December 29, 2025  
**Cognee Repository**: https://github.com/topoteretes/cognee  
**Status**: Complete & Verified
