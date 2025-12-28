# Cognee Built-in DataPoints - Quick Summary

## Complete List of 30+ Built-in DataPoint Classes

| #   | Class Name              | Module Path                                      | Purpose                                | Index Fields                         |
| --- | ----------------------- | ------------------------------------------------ | -------------------------------------- | ------------------------------------ |
| 1   | **DataPoint**           | `cognee/infrastructure/engine/models/`           | Base class for all data points         | -                                    |
| 2   | **ExtendableDataPoint** | `cognee/infrastructure/engine/models/`           | Extendable base class                  | -                                    |
| 3   | **Document**            | `cognee/modules/data/processing/document_types/` | Base document class                    | `["name"]`                           |
| 4   | **TextDocument**        | `cognee/modules/data/processing/document_types/` | Plain text files                       | Inherits from Document               |
| 5   | **PdfDocument**         | `cognee/modules/data/processing/document_types/` | PDF files                              | Inherits from Document               |
| 6   | **AudioDocument**       | `cognee/modules/data/processing/document_types/` | Audio files (auto-transcribed)         | Inherits from Document               |
| 7   | **DocumentChunk**       | `cognee/modules/chunking/models/`                | Text segments from documents           | `["text"]`                           |
| 8   | **Entity**              | `cognee/modules/engine/models/`                  | Named entities from text               | `["name"]`                           |
| 9   | **EntityType**          | `cognee/modules/engine/models/`                  | Entity type/classification             | `["name"]`                           |
| 10  | **Event**               | `cognee/modules/engine/models/`                  | Temporal events                        | `["name"]`                           |
| 11  | **Triplet**             | `cognee/modules/engine/models/`                  | Subject-predicate-object relationships | `["text"]`                           |
| 12  | **NodeSet**             | `cognee/modules/engine/models/`                  | Collection of related nodes            | -                                    |
| 13  | **TextSummary**         | `cognee/tasks/summarization/`                    | Summary of document chunk              | `["text"]`                           |
| 14  | **CodeSummary**         | `cognee/tasks/summarization/`                    | Summary of code file/part              | `["text"]`                           |
| 15  | **Repository**          | `cognee/shared/CodeGraphEntities.py`             | Code repository                        | -                                    |
| 16  | **CodeFile**            | `cognee/shared/CodeGraphEntities.py`             | Source code file                       | `["name"]`                           |
| 17  | **FunctionDefinition**  | `cognee/shared/CodeGraphEntities.py`             | Function/method definition             | `["source_code"]`                    |
| 18  | **ClassDefinition**     | `cognee/shared/CodeGraphEntities.py`             | Class definition                       | `["source_code"]`                    |
| 19  | **ImportStatement**     | `cognee/shared/CodeGraphEntities.py`             | Import statement in code               | -                                    |
| 20  | **CodePart**            | `cognee/shared/CodeGraphEntities.py`             | Code segment/part                      | -                                    |
| 21  | **WebPage**             | `cognee/tasks/web_scraper/`                      | Scraped web page                       | `["name", "description", "content"]` |
| 22  | **WebSite**             | `cognee/tasks/web_scraper/`                      | Website/domain being scraped           | `["name", "description"]`            |
| 23  | **ScrapingJob**         | `cognee/tasks/web_scraper/`                      | Scraping job configuration             | `["name", "description"]`            |
| 24  | **DatabaseSchema**      | `cognee/tasks/schema/`                           | Complete database schema               | `["description", "name"]`            |
| 25  | **SchemaTable**         | `cognee/tasks/schema/`                           | Individual table schema                | `["description", "name"]`            |
| 26  | **SchemaRelationship**  | `cognee/tasks/schema/`                           | Table relationships                    | `["description", "name"]`            |
| 27  | **FeedbackEnrichment**  | `cognee/tasks/feedback/`                         | User feedback data                     | `["text"]`                           |
| 28  | **GraphitiNode**        | `cognee/tasks/temporal_awareness/`               | Temporal graph node                    | `["name", "summary", "content"]`     |
| 29  | **Rule**                | `cognee/tasks/codingagents/`                     | Coding rule/best practice              | `["rule"]`                           |
| 30  | **RuleSet**             | `cognee/tasks/codingagents/`                     | Collection of coding rules             | -                                    |
| 31  | **Edge**                | `cognee/infrastructure/engine/models/`           | Relationship metadata                  | N/A (used with tuple syntax)         |

---

## Key DataPoint Families

### Core Knowledge Graph

- **Entity** - Named entities (person, place, org, etc.)
- **EntityType** - Classifications of entities
- **Event** - Temporal events with dates/intervals
- **Triplet** - RDF-like relationships

### Document Processing

- **Document** (+ TextDocument, PdfDocument, AudioDocument)
- **DocumentChunk** - Key class for semantic search indexing
- **TextSummary** - Generated summaries

### Code Analysis

- **Repository**
- **CodeFile**
- **FunctionDefinition**
- **ClassDefinition**
- **CodeSummary**

### Web & Data

- **WebPage** / **WebSite** / **ScrapingJob**
- **DatabaseSchema** / **SchemaTable** / **SchemaRelationship**

### Specialized

- **FeedbackEnrichment** - For improving KG
- **GraphitiNode** - Temporal/historical data
- **Rule** / **RuleSet** - Developer guidelines

---

## Quick Reference: Creating Instances

### Documents & Chunks

```python
from cognee.modules.data.processing.document_types import TextDocument
from cognee.modules.chunking.models import DocumentChunk

# Document
doc = TextDocument(
    name="article.txt",
    raw_data_location="/path/to/file.txt"
)

# Chunk (created during processing)
chunk = DocumentChunk(
    text="Content here...",
    chunk_size=128,
    chunk_index=0,
    cut_type="paragraph",
    is_part_of=doc
)
```

### Entities

```python
from cognee.modules.engine.models import Entity, EntityType

person_type = EntityType(name="Person", description="A human")
entity = Entity(
    name="John Doe",
    is_a=person_type,
    description="Example person"
)
```

### Knowledge Relationships

```python
from cognee.modules.engine.models import Triplet

triplet = Triplet(
    text="John works at TechCorp",
    from_node_id="john_id",
    to_node_id="techcorp_id"
)
```

### Code Analysis

```python
from cognee.shared.CodeGraphEntities import CodeFile, FunctionDefinition

code_file = CodeFile(
    name="main.py",
    file_path="/path/main.py",
    language="python"
)

func = FunctionDefinition(
    name="process_data",
    start_point=(10, 0),
    end_point=(20, 0),
    source_code="def process_data(): pass"
)
```

---

## Storage & Indexing

### Automatic Collection Creation

Each index_field creates a vector collection:

```
Entity (index_fields: ["name"])
  → Entity_name collection (for semantic search on entity names)

DocumentChunk (index_fields: ["text"])
  → DocumentChunk_text collection (for document search)

WebPage (index_fields: ["name", "description", "content"])
  → WebPage_name collection
  → WebPage_description collection
  → WebPage_content collection
```

### Adding to Knowledge Graph

```python
from cognee.tasks.storage import add_data_points

# Add single or multiple DataPoints
await add_data_points([entity, triplet, chunk])
```

---

## Core Metadata Pattern

All DataPoints include:

```python
{
    "id": UUID,                          # Auto-generated
    "created_at": int,                   # Unix timestamp (ms)
    "updated_at": int,                   # Unix timestamp (ms)
    "ontology_valid": bool,              # Validation flag
    "version": int,                      # Version tracking
    "topological_rank": Optional[int],   # Graph position
    "metadata": {
        "index_fields": list[str],       # Fields to embed/search
        "type": str                      # Class name
    },
    "type": str                          # Class name
}
```

---

## Collection Naming Convention

### Pattern: `{DataPointClass}_{FieldName}`

**Examples:**

- `DocumentChunk_text` - Text field of DocumentChunk
- `Entity_name` - Name field of Entity
- `WebPage_content` - Content field of WebPage
- `CodeFile_name` - Name field of CodeFile
- `FunctionDefinition_source_code` - Source code field

This allows filtering and searching specific fields within a DataPoint type.

---

## Common Workflows

### Workflow 1: Document → Knowledge Graph

```
TextDocument
  ↓ (chunking)
DocumentChunk
  ↓ (extraction)
Entity, Event, Triplet
  ↓ (storage)
Knowledge Graph
```

### Workflow 2: Web Scraping

```
ScrapingJob
  ↓ (execution)
WebPage
  ↓ (processing)
DocumentChunk
  ↓ (extraction)
Entity, Triplet
```

### Workflow 3: Code Analysis

```
Repository
  ↓
CodeFile
  ↓
FunctionDefinition, ClassDefinition, ImportStatement
  ↓
CodeSummary
```

---

## File System Locations

In your venv installation:

```
venv/Lib/site-packages/cognee/

Core Models:
├── infrastructure/engine/models/
│   ├── DataPoint.py
│   ├── ExtendableDataPoint.py
│   └── Edge.py
├── modules/
│   ├── chunking/models/
│   │   └── DocumentChunk.py
│   ├── engine/models/
│   │   ├── Entity.py
│   │   ├── EntityType.py
│   │   ├── Event.py
│   │   ├── Triplet.py
│   │   └── node_set.py
│   └── data/processing/document_types/
│       ├── Document.py
│       ├── TextDocument.py
│       ├── PdfDocument.py
│       └── AudioDocument.py
├── shared/
│   ├── CodeGraphEntities.py
│   └── data_models.py
└── tasks/
    ├── summarization/models.py
    ├── web_scraper/models.py
    ├── schema/models.py
    ├── feedback/models.py
    ├── codingagents/coding_rule_associations.py
    └── temporal_awareness/graphiti_model.py
```

---

## References

- Full detailed documentation: See `COGNEE_BUILTIN_DATAPOINTS.md`
- For custom DataPoints: Inherit from `DataPoint` and define fields + `metadata["index_fields"]`
- For relationships: Use `Edge` class with weight/weights for typed relationships
