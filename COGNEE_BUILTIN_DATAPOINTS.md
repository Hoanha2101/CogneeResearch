# Cognee Built-in DataPoint Classes - Complete Reference

## Overview

Cognee provides a comprehensive set of pre-defined DataPoint classes out-of-the-box for common use cases. These classes inherit from the base `DataPoint` class and define the structure for different types of knowledge entities.

---

## Base Classes

### 1. **DataPoint** (Base Class)

**File:** `cognee/infrastructure/engine/models/DataPoint.py`

The foundational class for all data points in Cognee.

```python
from cognee.infrastructure.engine import DataPoint
from uuid import UUID, uuid4
from datetime import datetime, timezone

class DataPoint(BaseModel):
    """Base class for all data points."""

    id: UUID = Field(default_factory=uuid4)
    created_at: int  # Unix timestamp in milliseconds
    updated_at: int  # Unix timestamp in milliseconds
    ontology_valid: bool = False
    version: int = 1
    topological_rank: Optional[int] = 0
    metadata: Optional[MetaData] = {"index_fields": []}
    type: str  # Defaults to class name
```

**Key Properties:**

- `id`: Unique identifier (UUID)
- `created_at`, `updated_at`: Automatic timestamps
- `metadata`: Contains `index_fields` list (fields that get embedded for search)
- `type`: Automatically set to the class name

---

### 2. **ExtendableDataPoint**

**File:** `cognee/infrastructure/engine/models/ExtendableDataPoint.py`

A simple extension of DataPoint for creating custom extendable data models.

```python
class ExtendableDataPoint(DataPoint):
    """Extendable data point for custom extensions."""
    pass
```

---

## Document-Related DataPoints

### 3. **Document** (Base for all documents)

**File:** `cognee/modules/data/processing/document_types/Document.py`

Base class for all document types in Cognee.

```python
class Document(DataPoint):
    name: str
    raw_data_location: str
    external_metadata: Optional[str]
    mime_type: str

    metadata: dict = {"index_fields": ["name"]}

    async def read(self, chunker_cls: Chunker, max_chunk_size: int) -> str:
        """Read and yield document content."""
        pass
```

**Fields:**

- `name`: Document name/title
- `raw_data_location`: Path to the actual file
- `external_metadata`: Optional metadata string
- `mime_type`: MIME type (e.g., "text/plain", "application/pdf")

**Index Fields:** `["name"]`

---

### 4. **TextDocument**

**File:** `cognee/modules/data/processing/document_types/TextDocument.py`

Specialized document for plain text files.

```python
class TextDocument(Document):
    type: str = "text"
    mime_type: str = "text/plain"
```

**Usage:**

```python
text_doc = TextDocument(
    name="my_article.txt",
    raw_data_location="/path/to/article.txt",
    mime_type="text/plain",
    external_metadata=None
)
```

---

### 5. **PdfDocument**

**File:** `cognee/modules/data/processing/document_types/PdfDocument.py`

Specialized document for PDF files.

```python
class PdfDocument(Document):
    type: str = "pdf"
```

**Usage:**

```python
pdf_doc = PdfDocument(
    name="research_paper.pdf",
    raw_data_location="/path/to/paper.pdf"
)
```

---

### 6. **AudioDocument**

**File:** `cognee/modules/data/processing/document_types/AudioDocument.py`

Specialized document for audio files. Automatically transcribes audio to text.

```python
class AudioDocument(Document):
    type: str = "audio"

    async def create_transcript(self):
        """Transcribe audio using LLM."""
        result = await LLMGateway.create_transcript(self.raw_data_location)
        return result.text
```

---

### 7. **DocumentChunk**

**File:** `cognee/modules/chunking/models/DocumentChunk.py`

Represents a chunk/segment of text from a document, created during text splitting.

```python
class DocumentChunk(DataPoint):
    text: str                          # The actual text content
    chunk_size: int                    # Size in tokens
    chunk_index: int                   # Position in document (0, 1, 2, ...)
    cut_type: str                      # How it was split ("paragraph", "sentence", etc.)
    is_part_of: Document               # Reference to parent document
    contains: List[Union[Entity, Event, tuple[Edge, Entity]]] = None  # Entities found in chunk

    metadata: dict = {"index_fields": ["text"]}
```

**Example Usage:**

```python
chunk = DocumentChunk(
    text="Machine learning is a subset of AI...",
    chunk_size=128,
    chunk_index=0,
    cut_type="paragraph",
    is_part_of=document,
    contains=None
)
```

**Collection Names:**

- `DocumentChunk_text` (for semantic search)

---

## Knowledge Graph Entity DataPoints

### 8. **Entity**

**File:** `cognee/modules/engine/models/Entity.py`

Represents a named entity (person, place, organization, concept, etc.) extracted from documents.

```python
class Entity(DataPoint):
    name: str                          # Entity name
    is_a: Optional[EntityType] = None  # Entity type reference
    description: str                   # Entity description

    metadata: dict = {"index_fields": ["name"]}
```

**Example Usage:**

```python
entity = Entity(
    name="Albert Einstein",
    is_a=entity_type,  # EntityType instance
    description="Theoretical physicist and Nobel laureate"
)
```

**Collection Names:**

- `Entity_name` (for semantic search on entity names)

---

### 9. **EntityType**

**File:** `cognee/modules/engine/models/EntityType.py`

Defines the type/category of entities (e.g., "Person", "Organization", "Location").

```python
class EntityType(DataPoint):
    name: str                 # Type name (e.g., "Person", "Company")
    description: str          # Description of the entity type

    metadata: dict = {"index_fields": ["name"]}
```

**Example Usage:**

```python
person_type = EntityType(
    name="Person",
    description="A human individual"
)

org_type = EntityType(
    name="Organization",
    description="A company, institution, or group"
)
```

---

### 10. **Triplet**

**File:** `cognee/modules/engine/models/Triplet.py`

Represents a knowledge triplet (subject-predicate-object relationship).

```python
class Triplet(DataPoint):
    text: str              # The relationship description
    from_node_id: str      # Source node ID
    to_node_id: str        # Target node ID

    metadata: dict = {"index_fields": ["text"]}
```

---

### 11. **Event**

**File:** `cognee/modules/engine/models/Event.py`

Represents a temporal event with optional location and attributes.

```python
class Event(DataPoint):
    name: str
    description: Optional[str] = None
    at: Optional[Timestamp] = None           # Specific moment
    during: Optional[Interval] = None        # Time range
    location: Optional[str] = None
    attributes: SkipValidation[Any] = None  # Dynamic attributes

    metadata: dict = {"index_fields": ["name"]}
```

**Example Usage:**

```python
event = Event(
    name="World War II",
    description="Major global conflict",
    during=Interval(start="1939-09-01", end="1945-09-02"),
    location="Global",
    attributes={"participants": ["Allies", "Axis"]}
)
```

---

### 12. **NodeSet**

**File:** `cognee/modules/engine/models/node_set.py`

Represents a collection/grouping of related nodes in the knowledge graph.

```python
class NodeSet(DataPoint):
    name: str  # Name of the node set collection
```

**Example Usage:**

```python
ruleset = NodeSet(name="Python_Best_Practices")
```

---

## Summarization DataPoints

### 13. **TextSummary**

**File:** `cognee/tasks/summarization/models.py`

Represents a summary of text extracted from a document chunk.

```python
class TextSummary(DataPoint):
    text: str                    # The summary text
    made_from: DocumentChunk     # Reference to source chunk

    metadata: dict = {"index_fields": ["text"]}
```

**Example Usage:**

```python
from uuid import uuid5

summary = TextSummary(
    id=uuid5(chunk.id, "TextSummary"),  # Deterministic ID
    made_from=chunk,
    text="This document discusses machine learning fundamentals..."
)
```

---

### 14. **CodeSummary**

**File:** `cognee/tasks/summarization/models.py`

Represents a summary of code from a source file.

```python
class CodeSummary(DataPoint):
    text: str                              # Summary text
    summarizes: Union[CodeFile, CodePart]  # What it summarizes

    metadata: dict = {"index_fields": ["text"]}
```

---

## Code-Related DataPoints

### 15. **Repository**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents a code repository or project.

```python
class Repository(DataPoint):
    path: str  # Repository path
```

---

### 16. **CodeFile**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents a source code file.

```python
class CodeFile(DataPoint):
    name: str
    file_path: str
    language: Optional[str] = None  # "python", "javascript", "java", etc.
    source_code: Optional[str] = None
    part_of: Optional[Repository] = None
    depends_on: Optional[List[ImportStatement]] = []
    provides_function_definition: Optional[List[FunctionDefinition]] = []
    provides_class_definition: Optional[List[ClassDefinition]] = []

    metadata: dict = {"index_fields": ["name"]}
```

---

### 17. **FunctionDefinition**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents a function/method definition in code.

```python
class FunctionDefinition(DataPoint):
    name: str
    start_point: tuple      # (line, column)
    end_point: tuple        # (line, column)
    source_code: str
    file_path: Optional[str] = None

    metadata: dict = {"index_fields": ["source_code"]}
```

---

### 18. **ClassDefinition**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents a class definition in code.

```python
class ClassDefinition(DataPoint):
    name: str
    start_point: tuple
    end_point: tuple
    source_code: str
    file_path: Optional[str] = None

    metadata: dict = {"index_fields": ["source_code"]}
```

---

### 19. **ImportStatement**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents an import statement in code.

```python
class ImportStatement(DataPoint):
    name: str
    module: str
    start_point: tuple
    end_point: tuple
    source_code: str
    file_path: Optional[str] = None
```

---

### 20. **CodePart**

**File:** `cognee/shared/CodeGraphEntities.py`

Represents a part/segment of source code.

```python
class CodePart(DataPoint):
    file_path: str
    source_code: Optional[str] = None
```

---

## Web Scraping DataPoints

### 21. **WebPage**

**File:** `cognee/tasks/web_scraper/models.py`

Represents a scraped web page.

```python
class WebPage(DataPoint):
    name: Optional[str]
    content: str                              # HTML/text content
    content_hash: str                         # Hash for deduplication
    scraped_at: datetime
    last_modified: Optional[datetime]
    status_code: int                          # HTTP status
    content_type: str                         # MIME type
    page_size: int                            # Size in bytes
    extraction_rules: Dict[str, Any]          # CSS selectors, XPath rules
    description: str

    metadata: dict = {"index_fields": ["name", "description", "content"]}
```

---

### 22. **WebSite**

**File:** `cognee/tasks/web_scraper/models.py`

Represents a website/domain being scraped.

```python
class WebSite(DataPoint):
    name: str
    base_url: str
    robots_txt: Optional[str]
    crawl_delay: float
    last_crawled: datetime
    page_count: int
    scraping_config: Dict[str, Any]
    description: str

    metadata: dict = {"index_fields": ["name", "description"]}
```

---

### 23. **ScrapingJob**

**File:** `cognee/tasks/web_scraper/models.py`

Represents a scraping job configuration.

```python
class ScrapingJob(DataPoint):
    name: str
    urls: List[str]
    schedule: Optional[str]           # Cron-like schedule
    status: str                        # "active", "paused", "completed", "failed"
    last_run: Optional[datetime]
    next_run: Optional[datetime]
    description: str

    metadata: dict = {"index_fields": ["name", "description"]}
```

---

## Database Schema DataPoints

### 24. **DatabaseSchema**

**File:** `cognee/tasks/schema/models.py`

Represents a complete database schema.

```python
class DatabaseSchema(DataPoint):
    name: str
    database_type: str              # "sqlite", "postgres", etc.
    tables: str                     # Schema format
    sample_data: str                # Example rows
    description: str

    metadata: dict = {"index_fields": ["description", "name"]}
```

---

### 25. **SchemaTable**

**File:** `cognee/tasks/schema/models.py`

Represents an individual table schema.

```python
class SchemaTable(DataPoint):
    name: str
    columns: str                    # Column definitions with types
    primary_key: Optional[str]
    foreign_keys: str               # Relationship definitions
    sample_rows: str                # Example data
    row_count_estimate: Optional[int]
    description: str

    metadata: dict = {"index_fields": ["description", "name"]}
```

---

### 26. **SchemaRelationship**

**File:** `cognee/tasks/schema/models.py`

Represents relationships between database tables.

```python
class SchemaRelationship(DataPoint):
    name: str
    source_table: str
    target_table: str
    relationship_type: str          # "foreign_key", "one_to_many", etc.
    source_column: str
    target_column: str
    description: str

    metadata: dict = {"index_fields": ["description", "name"]}
```

---

## Feedback & Temporal Awareness DataPoints

### 27. **FeedbackEnrichment**

**File:** `cognee/tasks/feedback/models.py`

Represents user feedback for improving knowledge graph accuracy.

```python
class FeedbackEnrichment(DataPoint):
    text: str                                      # Feedback text
    contains: Optional[List[Union[Entity, Event]]] = None
    question: str
    original_answer: str
    improved_answer: str
    feedback_id: UUID
    interaction_id: UUID
    belongs_to_set: Optional[List[NodeSet]] = None
    context: str = ""
    feedback_text: str = ""
    new_context: str = ""
    explanation: str = ""

    metadata: dict = {"index_fields": ["text"]}
```

---

### 28. **GraphitiNode**

**File:** `cognee/tasks/temporal_awareness/graphiti_model.py`

Represents a node in temporal/historical graphs.

```python
class GraphitiNode(DataPoint):
    content: Optional[str] = None
    name: Optional[str] = None
    summary: Optional[str] = None

    metadata: dict = {"index_fields": ["name", "summary", "content"]}
```

---

## Developer/Coding Agent DataPoints

### 29. **Rule**

**File:** `cognee/tasks/codingagents/coding_rule_associations.py`

Represents a coding rule or best practice.

```python
class Rule(DataPoint):
    text: str                                    # Rule description
    belongs_to_set: Optional[NodeSet] = None

    metadata: dict = {"index_fields": ["rule"]}  # Note: indexes "rule" not "text"
```

---

### 30. **RuleSet**

**File:** `cognee/tasks/codingagents/coding_rule_associations.py`

Represents a collection of coding rules.

```python
class RuleSet(DataPoint):
    rules: List[Rule]  # Collection of rules
```

---

## Edge Class (for Relationships)

### 31. **Edge**

**File:** `cognee/infrastructure/engine/models/Edge.py`

Defines edge properties for relationships between DataPoints.

```python
class Edge(BaseModel):
    weight: Optional[float] = None
    weights: Optional[Dict[str, float]] = None           # Multiple weights
    relationship_type: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None
    edge_text: Optional[str] = None                      # For rich embedding
```

**Usage Example:**

```python
from cognee.infrastructure.engine.models import Edge

has_items: (Edge(weight=0.5), list[Item])
contains: (Edge(relationship_type="contains", edge_text="contains items"), Entity)
```

---

## Usage Examples

### Example 1: Creating and Processing Documents

```python
import asyncio
from cognee.modules.data.processing.document_types import TextDocument, PdfDocument
from cognee.modules.chunking.models import DocumentChunk
from cognee.tasks.storage import add_data_points

async def process_documents():
    # Create documents
    text_doc = TextDocument(
        name="article.txt",
        raw_data_location="/path/to/article.txt"
    )

    pdf_doc = PdfDocument(
        name="paper.pdf",
        raw_data_location="/path/to/paper.pdf"
    )

    # Documents automatically create DocumentChunk instances when processed
    # DocumentChunks are stored and indexed
    await add_data_points([text_doc, pdf_doc])
```

---

### Example 2: Creating Entities and Building Knowledge Graph

```python
from cognee.modules.engine.models import Entity, EntityType
from cognee.tasks.storage import add_data_points

async def create_entities():
    # Create entity types
    person_type = EntityType(
        name="Person",
        description="A human individual"
    )

    company_type = EntityType(
        name="Organization",
        description="A company or institution"
    )

    # Create entities
    einstein = Entity(
        name="Albert Einstein",
        is_a=person_type,
        description="Theoretical physicist and Nobel laureate"
    )

    princeton = Entity(
        name="Princeton University",
        is_a=company_type,
        description="Prestigious research university"
    )

    # Store in knowledge graph
    await add_data_points([person_type, company_type, einstein, princeton])
```

---

### Example 3: Creating Summaries

```python
from cognee.modules.chunking.models import DocumentChunk
from cognee.tasks.summarization.models import TextSummary
from uuid import uuid5
from cognee.tasks.storage import add_data_points

async def create_summaries(chunks: list[DocumentChunk]):
    summaries = [
        TextSummary(
            id=uuid5(chunk.id, "TextSummary"),
            made_from=chunk,
            text=f"Summary of: {chunk.text[:100]}..."
        )
        for chunk in chunks
    ]

    await add_data_points(summaries)
```

---

### Example 4: Web Scraping Data

```python
from cognee.tasks.web_scraper.models import WebSite, WebPage, ScrapingJob
from datetime import datetime
from cognee.tasks.storage import add_data_points

async def setup_web_scraping():
    website = WebSite(
        name="Example News Site",
        base_url="https://example-news.com",
        robots_txt="/robots.txt",
        crawl_delay=1.0,
        last_crawled=datetime.now(),
        page_count=0,
        scraping_config={"css_rules": {"title": ".headline"}},
        description="News website scraper"
    )

    scraping_job = ScrapingJob(
        name="Daily News Scrape",
        urls=["https://example-news.com"],
        schedule="0 0 * * *",  # Daily at midnight
        status="active",
        description="Scrape headlines daily"
    )

    await add_data_points([website, scraping_job])
```

---

### Example 5: Code Analysis

```python
from cognee.shared.CodeGraphEntities import (
    Repository, CodeFile, FunctionDefinition, ClassDefinition
)
from cognee.tasks.storage import add_data_points

async def analyze_code():
    repo = Repository(path="/path/to/repo")

    code_file = CodeFile(
        name="main.py",
        file_path="/path/to/main.py",
        language="python",
        source_code="def hello(): print('Hello')\n",
        part_of=repo
    )

    function = FunctionDefinition(
        name="hello",
        start_point=(1, 0),
        end_point=(1, 30),
        source_code="def hello(): print('Hello')\n",
        file_path="/path/to/main.py"
    )

    await add_data_points([repo, code_file, function])
```

---

## Common Patterns

### 1. Understanding Index Fields

Index fields are the fields that get vectorized/embedded for semantic search:

```python
# DocumentChunk only indexes "text" field for search
DocumentChunk:
  - text: str                              ← INDEXED (vector search)
  - chunk_size: int                        ← NOT indexed (metadata only)
  - chunk_index: int                       ← NOT indexed
  metadata: {"index_fields": ["text"]}

# Custom DataPoint with multiple index fields
class Article(DataPoint):
    title: str
    content: str
    author: str

    metadata = {
        "index_fields": ["title", "content"]  # These 2 get embedded
        # author is stored but not searchable via embeddings
    }
```

---

### 2. Collection Names

For each indexed field, Cognee creates a collection for vector storage:

```
Collection Names Pattern: {DataPointClass}_{FieldName}

DocumentChunk with index_fields: ["text"]
  → Collection: DocumentChunk_text

Entity with index_fields: ["name"]
  → Collection: Entity_name

Article with index_fields: ["title", "content"]
  → Collections: Article_title, Article_content
```

---

### 3. Creating Relationships with Edge

```python
from cognee.infrastructure.engine.models import Edge

# Single weight relationship
author_edge: (Edge(weight=0.9), Author) = None

# Multiple weighted properties
has_written: (
    Edge(
        weights={"relevance": 0.8, "importance": 0.7},
        relationship_type="authored",
        properties={"year": 2024}
    ),
    list[Publication]
)

# Rich edge text for better embeddings
contains: (
    Edge(
        relationship_type="contains",
        edge_text="document contains the following topics and entities"
    ),
    Entity
)
```

---

## Summary Table

| Class                  | File                               | Index Fields                         | Purpose                  |
| ---------------------- | ---------------------------------- | ------------------------------------ | ------------------------ |
| **Document**           | `document_types/Document.py`       | `["name"]`                           | Base class for documents |
| **DocumentChunk**      | `chunking/models/DocumentChunk.py` | `["text"]`                           | Document segments        |
| **Entity**             | `engine/models/Entity.py`          | `["name"]`                           | Named entities           |
| **EntityType**         | `engine/models/EntityType.py`      | `["name"]`                           | Entity classifications   |
| **Event**              | `engine/models/Event.py`           | `["name"]`                           | Temporal events          |
| **TextSummary**        | `summarization/models.py`          | `["text"]`                           | Text summaries           |
| **WebPage**            | `web_scraper/models.py`            | `["name", "description", "content"]` | Scraped pages            |
| **CodeFile**           | `CodeGraphEntities.py`             | `["name"]`                           | Source code files        |
| **FeedbackEnrichment** | `feedback/models.py`               | `["text"]`                           | User feedback            |
| **Rule**               | `codingagents/...py`               | `["rule"]`                           | Coding rules             |

---

## Key Takeaways

1. **All DataPoints inherit from base DataPoint class** - giving them `id`, `created_at`, `updated_at`, `metadata`, `type` fields
2. **index_fields control vector embeddings** - only specified fields are searchable via semantic search
3. **Collections auto-created** - one per index field following `{ClassName}_{FieldName}` pattern
4. **Relationships use Edge class** - supporting weights, types, and rich edge text
5. **DocumentChunk is core to knowledge extraction** - created during document processing
6. **Entity & EntityType for knowledge graphs** - representing concepts and classifications
7. **Temporal support via Event class** - with Timestamp and Interval support
8. **Extensible design** - create custom DataPoints by inheriting from DataPoint
