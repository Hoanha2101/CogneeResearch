# Cognee Built-in DataPoints - File Locations & Source Code Reference

Complete file paths for all 30+ built-in DataPoint classes in the Cognee library.

## Quick Navigation

- **Base Classes**: [#base-classes]
- **Documents & Chunks**: [#documents--chunks]
- **Entities & Knowledge**: [#entities--knowledge-graph]
- **Code Analysis**: [#code-analysis]
- **Web & Schema**: [#web--database-schema]
- **Specialized**: [#specialized]

---

## Base Classes

### 1. DataPoint (Base Class)

**Full Path:** `cognee/infrastructure/engine/models/DataPoint.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/infrastructure/engine/models/DataPoint.py
```

**Import:**

```python
from cognee.infrastructure.engine import DataPoint
from cognee.infrastructure.engine.models.DataPoint import DataPoint
```

**Source Code Excerpt:**

```python
class DataPoint(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    created_at: int
    updated_at: int
    ontology_valid: bool = False
    version: int = 1
    topological_rank: Optional[int] = 0
    metadata: Optional[MetaData] = {"index_fields": []}
    type: str = Field(default_factory=lambda: DataPoint.__name__)
```

---

### 2. ExtendableDataPoint

**Full Path:** `cognee/infrastructure/engine/models/ExtendableDataPoint.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/infrastructure/engine/models/ExtendableDataPoint.py
```

**Import:**

```python
from cognee.infrastructure.engine.models.ExtendableDataPoint import ExtendableDataPoint
```

---

### 3. Edge (For Relationships)

**Full Path:** `cognee/infrastructure/engine/models/Edge.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/infrastructure/engine/models/Edge.py
```

**Import:**

```python
from cognee.infrastructure.engine.models.Edge import Edge
```

**Source Code Excerpt:**

```python
class Edge(BaseModel):
    weight: Optional[float] = None
    weights: Optional[Dict[str, float]] = None
    relationship_type: Optional[str] = None
    properties: Optional[Dict[str, Any]] = None
    edge_text: Optional[str] = None
```

---

## Documents & Chunks

### 4. Document (Base)

**Full Path:** `cognee/modules/data/processing/document_types/Document.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/data/processing/document_types/Document.py
```

**Import:**

```python
from cognee.modules.data.processing.document_types import Document
from cognee.modules.data.processing.document_types.Document import Document
```

**Source Code Excerpt:**

```python
class Document(DataPoint):
    name: str
    raw_data_location: str
    external_metadata: Optional[str]
    mime_type: str
    metadata: dict = {"index_fields": ["name"]}

    async def read(self, chunker_cls: Chunker, max_chunk_size: int) -> str:
        pass
```

---

### 5. TextDocument

**Full Path:** `cognee/modules/data/processing/document_types/TextDocument.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/data/processing/document_types/TextDocument.py
```

**Import:**

```python
from cognee.modules.data.processing.document_types import TextDocument
```

---

### 6. PdfDocument

**Full Path:** `cognee/modules/data/processing/document_types/PdfDocument.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/data/processing/document_types/PdfDocument.py
```

**Import:**

```python
from cognee.modules.data.processing.document_types import PdfDocument
```

---

### 7. AudioDocument

**Full Path:** `cognee/modules/data/processing/document_types/AudioDocument.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/data/processing/document_types/AudioDocument.py
```

**Import:**

```python
from cognee.modules.data.processing.document_types import AudioDocument
```

---

### 8. DocumentChunk

**Full Path:** `cognee/modules/chunking/models/DocumentChunk.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/chunking/models/DocumentChunk.py
```

**Import:**

```python
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.chunking.models.DocumentChunk import DocumentChunk
```

**Source Code Excerpt:**

```python
class DocumentChunk(DataPoint):
    text: str
    chunk_size: int
    chunk_index: int
    cut_type: str
    is_part_of: Document
    contains: List[Union[Entity, Event, tuple[Edge, Entity]]] = None
    metadata: dict = {"index_fields": ["text"]}
```

**Vector Collection:** `DocumentChunk_text`

---

## Entities & Knowledge Graph

### 9. Entity

**Full Path:** `cognee/modules/engine/models/Entity.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/Entity.py
```

**Import:**

```python
from cognee.modules.engine.models import Entity
from cognee.modules.engine.models.Entity import Entity
```

**Source Code Excerpt:**

```python
class Entity(DataPoint):
    name: str
    is_a: Optional[EntityType] = None
    description: str
    metadata: dict = {"index_fields": ["name"]}
```

**Vector Collection:** `Entity_name`

---

### 10. EntityType

**Full Path:** `cognee/modules/engine/models/EntityType.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/EntityType.py
```

**Import:**

```python
from cognee.modules.engine.models import EntityType
from cognee.modules.engine.models.EntityType import EntityType
```

**Source Code Excerpt:**

```python
class EntityType(DataPoint):
    name: str
    description: str
    metadata: dict = {"index_fields": ["name"]}
```

**Vector Collection:** `EntityType_name`

---

### 11. Event

**Full Path:** `cognee/modules/engine/models/Event.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/Event.py
```

**Import:**

```python
from cognee.modules.engine.models import Event
from cognee.modules.engine.models.Event import Event
```

**Source Code Excerpt:**

```python
class Event(DataPoint):
    name: str
    description: Optional[str] = None
    at: Optional[Timestamp] = None
    during: Optional[Interval] = None
    location: Optional[str] = None
    attributes: SkipValidation[Any] = None
    metadata: dict = {"index_fields": ["name"]}
```

**Vector Collection:** `Event_name`

---

### 12. Timestamp (For Events)

**Full Path:** `cognee/modules/engine/models/Timestamp.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/Timestamp.py
```

**Import:**

```python
from cognee.modules.engine.models import Timestamp
```

---

### 13. Interval (For Events)

**Full Path:** `cognee/modules/engine/models/Interval.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/Interval.py
```

**Import:**

```python
from cognee.modules.engine.models import Interval
```

---

### 14. Triplet

**Full Path:** `cognee/modules/engine/models/Triplet.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/Triplet.py
```

**Import:**

```python
from cognee.modules.engine.models import Triplet
from cognee.modules.engine.models.Triplet import Triplet
```

**Source Code Excerpt:**

```python
class Triplet(DataPoint):
    text: str
    from_node_id: str
    to_node_id: str
    metadata: dict = {"index_fields": ["text"]}
```

**Vector Collection:** `Triplet_text`

---

### 15. NodeSet

**Full Path:** `cognee/modules/engine/models/node_set.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/modules/engine/models/node_set.py
```

**Import:**

```python
from cognee.modules.engine.models import NodeSet
from cognee.modules.engine.models.node_set import NodeSet
```

**Source Code Excerpt:**

```python
class NodeSet(DataPoint):
    name: str
```

---

## Summarization

### 16. TextSummary

**Full Path:** `cognee/tasks/summarization/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/summarization/models.py
```

**Import:**

```python
from cognee.tasks.summarization.models import TextSummary
```

**Source Code Excerpt:**

```python
class TextSummary(DataPoint):
    text: str
    made_from: DocumentChunk
    metadata: dict = {"index_fields": ["text"]}
```

**Vector Collection:** `TextSummary_text`

---

### 17. CodeSummary

**Full Path:** `cognee/tasks/summarization/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/summarization/models.py
```

**Import:**

```python
from cognee.tasks.summarization.models import CodeSummary
```

**Source Code Excerpt:**

```python
class CodeSummary(DataPoint):
    text: str
    summarizes: Union[CodeFile, CodePart]
    metadata: dict = {"index_fields": ["text"]}
```

**Vector Collection:** `CodeSummary_text`

---

## Code Analysis

### 18. Repository

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import Repository
```

**Source Code Excerpt:**

```python
class Repository(DataPoint):
    path: str
```

---

### 19. CodeFile

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import CodeFile
```

**Source Code Excerpt:**

```python
class CodeFile(DataPoint):
    name: str
    file_path: str
    language: Optional[str] = None
    source_code: Optional[str] = None
    part_of: Optional[Repository] = None
    depends_on: Optional[List[ImportStatement]] = []
    provides_function_definition: Optional[List[FunctionDefinition]] = []
    provides_class_definition: Optional[List[ClassDefinition]] = []
    metadata: dict = {"index_fields": ["name"]}
```

**Vector Collection:** `CodeFile_name`

---

### 20. FunctionDefinition

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import FunctionDefinition
```

**Source Code Excerpt:**

```python
class FunctionDefinition(DataPoint):
    name: str
    start_point: tuple
    end_point: tuple
    source_code: str
    file_path: Optional[str] = None
    metadata: dict = {"index_fields": ["source_code"]}
```

**Vector Collection:** `FunctionDefinition_source_code`

---

### 21. ClassDefinition

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import ClassDefinition
```

**Source Code Excerpt:**

```python
class ClassDefinition(DataPoint):
    name: str
    start_point: tuple
    end_point: tuple
    source_code: str
    file_path: Optional[str] = None
    metadata: dict = {"index_fields": ["source_code"]}
```

**Vector Collection:** `ClassDefinition_source_code`

---

### 22. ImportStatement

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import ImportStatement
```

**Source Code Excerpt:**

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

### 23. CodePart

**Full Path:** `cognee/shared/CodeGraphEntities.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/shared/CodeGraphEntities.py
```

**Import:**

```python
from cognee.shared.CodeGraphEntities import CodePart
```

**Source Code Excerpt:**

```python
class CodePart(DataPoint):
    file_path: str
    source_code: Optional[str] = None
```

---

## Web & Database Schema

### 24. WebPage

**Full Path:** `cognee/tasks/web_scraper/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/web_scraper/models.py
```

**Import:**

```python
from cognee.tasks.web_scraper.models import WebPage
```

**Source Code Excerpt:**

```python
class WebPage(DataPoint):
    name: Optional[str]
    content: str
    content_hash: str
    scraped_at: datetime
    last_modified: Optional[datetime]
    status_code: int
    content_type: str
    page_size: int
    extraction_rules: Dict[str, Any]
    description: str
    metadata: dict = {"index_fields": ["name", "description", "content"]}
```

**Vector Collections:** `WebPage_name`, `WebPage_description`, `WebPage_content`

---

### 25. WebSite

**Full Path:** `cognee/tasks/web_scraper/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/web_scraper/models.py
```

**Import:**

```python
from cognee.tasks.web_scraper.models import WebSite
```

**Source Code Excerpt:**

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

**Vector Collections:** `WebSite_name`, `WebSite_description`

---

### 26. ScrapingJob

**Full Path:** `cognee/tasks/web_scraper/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/web_scraper/models.py
```

**Import:**

```python
from cognee.tasks.web_scraper.models import ScrapingJob
```

**Source Code Excerpt:**

```python
class ScrapingJob(DataPoint):
    name: str
    urls: List[str]
    schedule: Optional[str]
    status: str
    last_run: Optional[datetime]
    next_run: Optional[datetime]
    description: str
    metadata: dict = {"index_fields": ["name", "description"]}
```

**Vector Collections:** `ScrapingJob_name`, `ScrapingJob_description`

---

### 27. DatabaseSchema

**Full Path:** `cognee/tasks/schema/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/schema/models.py
```

**Import:**

```python
from cognee.tasks.schema.models import DatabaseSchema
```

**Source Code Excerpt:**

```python
class DatabaseSchema(DataPoint):
    name: str
    database_type: str
    tables: str
    sample_data: str
    description: str
    metadata: dict = {"index_fields": ["description", "name"]}
```

**Vector Collections:** `DatabaseSchema_description`, `DatabaseSchema_name`

---

### 28. SchemaTable

**Full Path:** `cognee/tasks/schema/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/schema/models.py
```

**Import:**

```python
from cognee.tasks.schema.models import SchemaTable
```

**Source Code Excerpt:**

```python
class SchemaTable(DataPoint):
    name: str
    columns: str
    primary_key: Optional[str]
    foreign_keys: str
    sample_rows: str
    row_count_estimate: Optional[int]
    description: str
    metadata: dict = {"index_fields": ["description", "name"]}
```

**Vector Collections:** `SchemaTable_description`, `SchemaTable_name`

---

### 29. SchemaRelationship

**Full Path:** `cognee/tasks/schema/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/schema/models.py
```

**Import:**

```python
from cognee.tasks.schema.models import SchemaRelationship
```

**Source Code Excerpt:**

```python
class SchemaRelationship(DataPoint):
    name: str
    source_table: str
    target_table: str
    relationship_type: str
    source_column: str
    target_column: str
    description: str
    metadata: dict = {"index_fields": ["description", "name"]}
```

**Vector Collections:** `SchemaRelationship_description`, `SchemaRelationship_name`

---

## Specialized

### 30. FeedbackEnrichment

**Full Path:** `cognee/tasks/feedback/models.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/feedback/models.py
```

**Import:**

```python
from cognee.tasks.feedback.models import FeedbackEnrichment
```

**Source Code Excerpt:**

```python
class FeedbackEnrichment(DataPoint):
    text: str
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

**Vector Collection:** `FeedbackEnrichment_text`

---

### 31. GraphitiNode

**Full Path:** `cognee/tasks/temporal_awareness/graphiti_model.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/temporal_awareness/graphiti_model.py
```

**Import:**

```python
from cognee.tasks.temporal_awareness.graphiti_model import GraphitiNode
```

**Source Code Excerpt:**

```python
class GraphitiNode(DataPoint):
    content: Optional[str] = None
    name: Optional[str] = None
    summary: Optional[str] = None
    metadata: dict = {"index_fields": ["name", "summary", "content"]}
```

**Vector Collections:** `GraphitiNode_name`, `GraphitiNode_summary`, `GraphitiNode_content`

---

### 32. Rule

**Full Path:** `cognee/tasks/codingagents/coding_rule_associations.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/codingagents/coding_rule_associations.py
```

**Import:**

```python
from cognee.tasks.codingagents.coding_rule_associations import Rule
```

**Source Code Excerpt:**

```python
class Rule(DataPoint):
    text: str = Field(..., description="The coding rule")
    belongs_to_set: Optional[NodeSet] = None
    metadata: dict = {"index_fields": ["rule"]}
```

**Vector Collection:** `Rule_rule`

---

### 33. RuleSet

**Full Path:** `cognee/tasks/codingagents/coding_rule_associations.py`

**Installation Path:**

```
<venv>/Lib/site-packages/cognee/tasks/codingagents/coding_rule_associations.py
```

**Import:**

```python
from cognee.tasks.codingagents.coding_rule_associations import RuleSet
```

**Source Code Excerpt:**

```python
class RuleSet(DataPoint):
    rules: List[Rule] = Field(
        ...,
        description="List of developer rules"
    )
```

---

## Directory Structure

```
<venv>/Lib/site-packages/cognee/
│
├── infrastructure/engine/models/
│   ├── DataPoint.py                    (1)
│   ├── ExtendableDataPoint.py           (2)
│   └── Edge.py                          (3)
│
├── modules/
│   ├── chunking/models/
│   │   └── DocumentChunk.py             (8)
│   ├── engine/models/
│   │   ├── Entity.py                    (9)
│   │   ├── EntityType.py                (10)
│   │   ├── Event.py                     (11)
│   │   ├── Timestamp.py                 (12)
│   │   ├── Interval.py                  (13)
│   │   ├── Triplet.py                   (14)
│   │   └── node_set.py                  (15)
│   └── data/processing/document_types/
│       ├── Document.py                  (4)
│       ├── TextDocument.py              (5)
│       ├── PdfDocument.py               (6)
│       └── AudioDocument.py             (7)
│
├── shared/
│   └── CodeGraphEntities.py             (18-23)
│
└── tasks/
    ├── summarization/models.py          (16-17)
    ├── web_scraper/models.py            (24-26)
    ├── schema/models.py                 (27-29)
    ├── feedback/models.py               (30)
    ├── temporal_awareness/
    │   └── graphiti_model.py            (31)
    └── codingagents/
        └── coding_rule_associations.py  (32-33)
```

---

## Common Imports Pattern

```python
# From infrastructure
from cognee.infrastructure.engine import DataPoint
from cognee.infrastructure.engine.models.Edge import Edge

# From modules
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.engine.models import (
    Entity, EntityType, Event, Triplet, NodeSet
)
from cognee.modules.data.processing.document_types import (
    Document, TextDocument, PdfDocument, AudioDocument
)

# From shared
from cognee.shared.CodeGraphEntities import (
    Repository, CodeFile, FunctionDefinition, ClassDefinition
)

# From tasks
from cognee.tasks.summarization.models import TextSummary, CodeSummary
from cognee.tasks.web_scraper.models import WebPage, WebSite, ScrapingJob
from cognee.tasks.schema.models import DatabaseSchema, SchemaTable
from cognee.tasks.feedback.models import FeedbackEnrichment
from cognee.tasks.temporal_awareness.graphiti_model import GraphitiNode
from cognee.tasks.codingagents.coding_rule_associations import Rule, RuleSet
```

---

## Handy Commands

### Find all DataPoint imports

```bash
grep -r "class.*DataPoint" <venv>/Lib/site-packages/cognee/
```

### Search for usage examples

```bash
grep -r "DocumentChunk\|Entity\|Event" <venv>/Lib/site-packages/cognee/tests/
```

### List all vector collections

```bash
# Collections follow pattern: {ClassName}_{FieldName}
# Check index_fields in each class metadata dict
```

---

## Version Information

These file paths and structures are valid for Cognee version 0.7.0+

For the latest version, check: https://github.com/topoteretes/cognee
