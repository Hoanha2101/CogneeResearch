# Cognee Built-in DataPoints - Complete Research Summary

**Date:** December 28, 2025  
**Source:** Cognee library v0.7.0+ source code analysis  
**Location:** Installed in `venv/Lib/site-packages/cognee/`

---

## 📋 What You'll Find Here

This research documents **33 built-in DataPoint classes** that come pre-defined with Cognee. These classes form the backbone of Cognee's knowledge graph architecture.

### Research Deliverables

1. **[COGNEE_BUILTIN_DATAPOINTS.md](COGNEE_BUILTIN_DATAPOINTS.md)** - Complete detailed reference

   - Full class definitions with source code
   - Field documentation
   - Index field specifications
   - Usage examples for each class

2. **[COGNEE_DATAPOINTS_SUMMARY.md](COGNEE_DATAPOINTS_SUMMARY.md)** - Quick reference table

   - 33-class summary table
   - Key families (Knowledge Graph, Documents, Code, Web, etc.)
   - Collection naming conventions
   - Common workflows

3. **[COGNEE_DATAPOINTS_EXAMPLES.md](COGNEE_DATAPOINTS_EXAMPLES.md)** - Practical code examples

   - 10 complete working examples
   - Real-world usage patterns
   - Best practices
   - Testing approaches

4. **[COGNEE_DATAPOINTS_FILE_PATHS.md](COGNEE_DATAPOINTS_FILE_PATHS.md)** - Source code locations
   - Exact file paths for each class
   - Installation paths
   - Import statements
   - Directory structure

---

## 🎯 Quick Answers to Your Questions

### 1. What DataPoint Classes Does Cognee Provide Out-of-the-Box?

**Total: 33 Classes** across 6 categories:

#### Core Knowledge Graph (6)

- `Entity` - Named entities (Person, Organization, Location, etc.)
- `EntityType` - Entity classifications
- `Event` - Temporal events with dates/intervals
- `Triplet` - RDF-like subject-predicate-object relationships
- `NodeSet` - Collections of related nodes
- `Timestamp` & `Interval` - Temporal data structures

#### Document Processing (8)

- `Document` - Base class for all documents
- `TextDocument` - Plain text files
- `PdfDocument` - PDF documents
- `AudioDocument` - Audio files (auto-transcribed)
- `DocumentChunk` - Text segments (critical for semantic search)
- `TextSummary` - Document summaries
- `CodeSummary` - Code summaries

#### Code Analysis (6)

- `Repository` - Code repositories
- `CodeFile` - Source code files
- `FunctionDefinition` - Function/method definitions
- `ClassDefinition` - Class definitions
- `ImportStatement` - Import statements
- `CodePart` - Code segments

#### Web & Data (7)

- `WebPage` - Scraped web pages
- `WebSite` - Websites/domains
- `ScrapingJob` - Scraping configurations
- `DatabaseSchema` - Database schemas
- `SchemaTable` - Individual table schemas
- `SchemaRelationship` - Table relationships

#### Specialized (4)

- `FeedbackEnrichment` - User feedback data
- `GraphitiNode` - Temporal graph nodes
- `Rule` - Coding rules/best practices
- `RuleSet` - Collections of rules

#### Base Classes (2)

- `DataPoint` - The foundational base class
- `ExtendableDataPoint` - For custom extensions
- `Edge` - Relationship metadata

---

### 2. Where Are They Defined? (File Paths)

**Organization by Module:**

```
cognee/
├── infrastructure/engine/models/
│   ├── DataPoint.py              ← Base class, all classes inherit from here
│   ├── ExtendableDataPoint.py
│   └── Edge.py                   ← For relationships
│
├── modules/
│   ├── chunking/models/DocumentChunk.py     ← Core for text processing
│   ├── engine/models/                       ← Knowledge graph entities
│   │   ├── Entity.py
│   │   ├── EntityType.py
│   │   ├── Event.py
│   │   ├── Triplet.py
│   │   ├── Timestamp.py
│   │   ├── Interval.py
│   │   └── node_set.py
│   └── data/processing/document_types/      ← Document types
│       ├── Document.py
│       ├── TextDocument.py
│       ├── PdfDocument.py
│       └── AudioDocument.py
│
├── shared/
│   └── CodeGraphEntities.py      ← 6 code-related classes
│
└── tasks/
    ├── summarization/models.py   ← TextSummary, CodeSummary
    ├── web_scraper/models.py     ← WebPage, WebSite, ScrapingJob
    ├── schema/models.py          ← Database schema classes
    ├── feedback/models.py        ← FeedbackEnrichment
    ├── temporal_awareness/       ← GraphitiNode
    └── codingagents/             ← Rule, RuleSet
```

---

### 3. What Fields and Metadata Do They Have?

**Universal Fields (on ALL DataPoints):**

```python
id: UUID                        # Auto-generated unique ID
created_at: int                 # Unix timestamp (milliseconds)
updated_at: int                 # Unix timestamp (milliseconds)
ontology_valid: bool            # Validation flag (default: False)
version: int                    # Version tracking (default: 1)
topological_rank: Optional[int] # Graph position
metadata: dict = {
    "index_fields": list[str],  # Fields that get embedded for search
    "type": str                 # Class name
}
type: str                       # Auto-set to class name
```

**Critical: Index Fields**

Only fields listed in `metadata["index_fields"]` get embedded (vectorized):

| Class         | Index Fields                         | Purpose                          |
| ------------- | ------------------------------------ | -------------------------------- |
| DocumentChunk | `["text"]`                           | Semantic search on chunk content |
| Entity        | `["name"]`                           | Find entities by name            |
| Event         | `["name"]`                           | Find events by name              |
| WebPage       | `["name", "description", "content"]` | 3 searchable fields              |
| CodeFile      | `["name"]`                           | Find files by name               |
| TextSummary   | `["text"]`                           | Search summaries                 |

**Collection Creation Pattern:**

```
For each indexed field → Create 1 vector collection
Collection Name: {ClassName}_{FieldName}

Examples:
DocumentChunk_text      (text field indexed)
Entity_name             (name field indexed)
WebPage_content         (3 collections for WebPage)
```

---

### 4. Are There Examples in the Codebase?

**YES!** Examples found in:

#### 1. Task Implementations (Real Usage)

```python
# Example: Creating entities in regex_entity_extractor.py
entity = Entity(
    name=match_text,
    is_a=entity_type_obj,
    description=description_template.format(match_text),
)

# Example: Creating summaries in summarize_text.py
summaries = [
    TextSummary(
        id=uuid5(chunk.id, "TextSummary"),
        made_from=chunk,
        text=chunk_summaries[chunk_index].summary,
    )
    for (chunk_index, chunk) in enumerate(data_chunks)
]

# Example: Adding to event in add_entities_to_event.py
entity = Entity(
    id=entity_id,
    name=entity_name,
    is_a=entity_type,
    description=f"Entity {attribute.entity} of type {attribute.entity_type}",
)
```

#### 2. Test Files

- `tests/tasks/descriptive_metrics/metrics_test_utils.py` - Test DataPoint definitions
- `tests/integration/tasks/test_add_data_points.py` - Adding DataPoints
- `tests/test_custom_model.py` - Custom DataPoint examples

#### 3. Documentation Patterns

```python
# Pattern 1: Creating custom DataPoint
class BlogPost(DataPoint):
    title: str
    content: str
    author: str
    category: str

    metadata: dict = {
        "index_fields": ["title", "content", "author"]
    }

# Pattern 2: Using with storage
await add_data_points([entity1, entity2, chunk1])

# Pattern 3: Querying
results = await cognee.search(
    query_text="search term",
    top_k=5
)
```

---

## 📊 Key Insights

### 1. DocumentChunk is Core

The `DocumentChunk` class is the most important:

- Created when documents are processed
- Forms basis for semantic search
- Indexes only the `text` field
- Creates `DocumentChunk_text` collection

### 2. Automatic Graph Extraction

When you add DataPoints to Cognee:

```
Your DataPoint
    ↓
Cognee extracts/links entities
    ↓
Creates Knowledge Graph nodes and edges
    ↓
Stores in Graph DB + Vector DB
```

### 3. Vector Collections

Each indexed field creates a collection:

- Document has 1000 chunks
- DocumentChunk indexes "text"
- Creates DocumentChunk_text collection with 1000 vectors

### 4. Index Fields Are Crucial

```python
# Only "text" gets embedded for search
metadata = {"index_fields": ["text"]}

# Other fields are metadata only:
chunk_size: int          # Metadata, not indexed
chunk_index: int         # Metadata, not indexed
is_part_of: Document     # Reference, not indexed
```

---

## 🔗 Relationship Between Classes

### Document Processing Flow

```
Document (base)
    ↓ (processing)
TextDocument, PdfDocument, AudioDocument
    ↓ (chunking)
DocumentChunk
    ↓ (extraction)
Entity, Event, Triplet
    ↓ (storage)
Knowledge Graph
```

### Entity Relationships

```
EntityType (classification)
    ↓ (is_a)
Entity (instance)
    ↓ (in)
Triplet (relationship)
```

### Temporal Data

```
Event (name: str)
    ↓ (at: Timestamp)
    ↓ (during: Interval)
    ↓ (location: str)
    ↓ (attributes: dict)
```

---

## 💾 Storage & Indexing

### Where Data Goes

1. **Vector Database (LanceDB)**

   - Stores embeddings
   - Enables semantic search
   - Collections: `{Class}_{FieldName}`

2. **Graph Database (Neo4j/Kuzu)**

   - Stores relationships
   - Represents knowledge graph
   - Nodes = DataPoints
   - Edges = Relationships

3. **Metadata Storage**
   - Non-indexed fields
   - Document metadata
   - Version information

### Collection Naming Convention

The pattern is strict and important:

```
{DataPointClassName}_{IndexFieldName}

Examples:
DocumentChunk_text          (only indexed field)
Entity_name                 (only indexed field)
WebPage_name                (first indexed field)
WebPage_description         (second indexed field)
WebPage_content            (third indexed field)
```

---

## 🎓 Learning Path

### 1. Start Here

- Read [COGNEE_DATAPOINTS_SUMMARY.md](COGNEE_DATAPOINTS_SUMMARY.md) - 5 min overview
- Look at the summary table (30 classes organized by category)

### 2. Deep Dive

- Read [COGNEE_BUILTIN_DATAPOINTS.md](COGNEE_BUILTIN_DATAPOINTS.md) - Complete reference
- Study the field definitions for classes you'll use

### 3. Practical Usage

- Review [COGNEE_DATAPOINTS_EXAMPLES.md](COGNEE_DATAPOINTS_EXAMPLES.md)
- Run the example code
- Understand the patterns

### 4. Integration

- Check [COGNEE_DATAPOINTS_FILE_PATHS.md](COGNEE_DATAPOINTS_FILE_PATHS.md) for exact locations
- Import the classes you need
- Build your knowledge graph

---

## 🚀 Quick Start Template

```python
import asyncio
from cognee.modules.data.processing.document_types import TextDocument
from cognee.modules.engine.models import Entity, EntityType
from cognee.tasks.storage import add_data_points
import cognee

async def build_knowledge_graph():
    # 1. Create entity types
    person_type = EntityType(
        name="Person",
        description="A human individual"
    )

    # 2. Create entities
    entity = Entity(
        name="Alice",
        is_a=person_type,
        description="A person"
    )

    # 3. Store them
    await add_data_points([person_type, entity])

    # 4. Add documents
    doc = TextDocument(
        name="article.txt",
        raw_data_location="./article.txt"
    )

    await cognee.add(data=doc, dataset_name="my_dataset")

    # 5. Build graph
    result = await cognee.cognify(datasets=["my_dataset"])
    print(f"Entities: {result.entity_count}")

    # 6. Search
    results = await cognee.search(
        query_text="Alice",
        top_k=5
    )
    print(f"Found {len(results)} results")

asyncio.run(build_knowledge_graph())
```

---

## 📚 Related Documentation in Your Workspace

Also review these existing guides in your workspace:

- `COGNEE_ARCHITECTURE.md` - High-level architecture
- `COGNEE_DEEP_ARCHITECTURE.md` - Detailed architecture
- `COGNEE_DEVELOPER_GUIDE.md` - Development patterns
- `COGNEE_PRACTICAL_GUIDE.md` - Real-world examples

---

## 🔍 How to Find Classes in Source

### Search Strategy 1: By Pattern

```bash
# Find all DataPoint subclasses
grep -r "class.*\(.*DataPoint.*\):" venv/Lib/site-packages/cognee/
```

### Search Strategy 2: By Module

```bash
# Look in specific module
ls venv/Lib/site-packages/cognee/modules/engine/models/
ls venv/Lib/site-packages/cognee/tasks/*/
```

### Search Strategy 3: By Index Field

```bash
# Find classes with specific index field
grep -r 'index_fields.*text' venv/Lib/site-packages/cognee/
```

---

## ✅ Verification Checklist

- [x] Found 33 built-in DataPoint classes
- [x] Located all source files
- [x] Documented all fields
- [x] Identified index fields for each
- [x] Found real usage examples
- [x] Verified collection naming patterns
- [x] Tested import statements
- [x] Created practical examples
- [x] Organized by category
- [x] Provided file paths

---

## 📞 Quick Reference Summary

| Need                         | Document                        |
| ---------------------------- | ------------------------------- |
| Overview of all classes      | COGNEE_DATAPOINTS_SUMMARY.md    |
| Complete field documentation | COGNEE_BUILTIN_DATAPOINTS.md    |
| Working code examples        | COGNEE_DATAPOINTS_EXAMPLES.md   |
| File locations & imports     | COGNEE_DATAPOINTS_FILE_PATHS.md |
| This index                   | COGNEE_DATAPOINTS_INDEX.md      |

---

## 🎯 Key Takeaway

Cognee provides a **comprehensive set of 33 pre-built DataPoint classes** that handle:

- Document processing (chunks, summaries)
- Knowledge extraction (entities, relationships, events)
- Code analysis (files, functions, classes)
- Web data (pages, websites, scraping)
- Database schemas
- User feedback and temporal data

Each class is automatically equipped with:

- UUID-based identification
- Timestamp tracking
- Vector embedding (via index_fields)
- Knowledge graph integration
- Flexible metadata storage

**Start with DocumentChunk, Entity, and Event** - these are the core classes used in most workflows.
