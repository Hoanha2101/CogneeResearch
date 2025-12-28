# Cognee DataPoints - Practical Usage Examples

This guide shows real-world examples of using Cognee's built-in DataPoints.

---

## Example 1: Complete Document Processing Pipeline

```python
import asyncio
from cognee.modules.data.processing.document_types import (
    TextDocument, PdfDocument, AudioDocument
)
from cognee.tasks.storage import add_data_points
import cognee

async def process_knowledge_base():
    """Process multiple document types into knowledge graph."""

    # 1. Create documents
    documents = [
        TextDocument(
            name="ML_Basics.txt",
            raw_data_location="./data/ml_basics.txt"
        ),
        PdfDocument(
            name="research_paper.pdf",
            raw_data_location="./data/paper.pdf"
        ),
        AudioDocument(
            name="lecture.mp3",
            raw_data_location="./data/lecture.mp3"
        )
    ]

    # 2. Add to cognee (automatically chunks documents)
    for doc in documents:
        await cognee.add(
            data=doc,
            dataset_name="knowledge_base"
        )

    # 3. Build knowledge graph (extracts entities, relationships)
    print("Building knowledge graph...")
    cognify_result = await cognee.cognify(
        datasets=["knowledge_base"],
        run_in_background=False
    )

    print(f"✅ Extracted {cognify_result.entity_count} entities")
    print(f"✅ Found {cognify_result.relationship_count} relationships")

    # 4. Search the knowledge graph
    results = await cognee.search(
        query_text="machine learning algorithms",
        top_k=5
    )

    print(f"Found {len(results)} results")
    for result in results:
        print(f"  - {result.data[0].text[:100]}...")

# Run the pipeline
asyncio.run(process_knowledge_base())
```

---

## Example 2: Working with Entities and EntityTypes

```python
import asyncio
from cognee.modules.engine.models import Entity, EntityType
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.data.processing.document_types import TextDocument
from cognee.tasks.storage import add_data_points
from uuid import uuid4

async def build_person_knowledge_graph():
    """Create a knowledge graph about famous scientists."""

    # 1. Define entity types
    person_type = EntityType(
        id=uuid4(),
        name="Person",
        description="A human individual with notable achievements"
    )

    organization_type = EntityType(
        id=uuid4(),
        name="Organization",
        description="An institution or company"
    )

    field_type = EntityType(
        id=uuid4(),
        name="Field",
        description="An area of scientific study"
    )

    # 2. Create entities
    einstein = Entity(
        id=uuid4(),
        name="Albert Einstein",
        is_a=person_type,
        description="Physicist who developed the theory of relativity"
    )

    marie_curie = Entity(
        id=uuid4(),
        name="Marie Curie",
        is_a=person_type,
        description="Physicist and chemist, discovered radioactivity"
    )

    princeton = Entity(
        id=uuid4(),
        name="Princeton University",
        is_a=organization_type,
        description="Research university where Einstein worked"
    )

    physics = Entity(
        id=uuid4(),
        name="Physics",
        is_a=field_type,
        description="Study of matter and energy"
    )

    # 3. Store in knowledge graph
    data_points = [
        person_type, organization_type, field_type,
        einstein, marie_curie, princeton, physics
    ]

    await add_data_points(data_points)
    print(f"✅ Added {len(data_points)} entities to knowledge graph")

asyncio.run(build_person_knowledge_graph())
```

---

## Example 3: Creating and Searching Document Chunks

```python
import asyncio
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.data.processing.document_types import TextDocument
from cognee.tasks.storage import add_data_points
from uuid import uuid4
import cognee

async def chunk_and_search():
    """Chunk documents and enable semantic search."""

    # Create a sample document
    doc = TextDocument(
        name="AI_Guide.txt",
        raw_data_location="./data/ai_guide.txt"
    )

    # Chunks are created automatically during cognify
    # But here's how to manually create and add chunks:

    chunk1 = DocumentChunk(
        id=uuid4(),
        text="Machine Learning is a subset of Artificial Intelligence that enables systems to learn from data.",
        chunk_size=17,
        chunk_index=0,
        cut_type="sentence",
        is_part_of=doc
    )

    chunk2 = DocumentChunk(
        id=uuid4(),
        text="Deep Learning uses neural networks with multiple layers to process complex patterns.",
        chunk_size=16,
        chunk_index=1,
        cut_type="sentence",
        is_part_of=doc
    )

    # Store chunks (creates DocumentChunk_text collection for semantic search)
    await add_data_points([chunk1, chunk2])

    # Search chunks semantically
    results = await cognee.search(
        query_text="neural networks and deep learning",
        top_k=10
    )

    print(f"Found {len(results)} relevant chunks:")
    for result in results:
        print(f"  Chunk {result.data[0].chunk_index}: {result.data[0].text[:80]}...")

asyncio.run(chunk_and_search())
```

---

## Example 4: Event Timeline Creation

```python
import asyncio
from cognee.modules.engine.models import Event, Entity, EntityType
from cognee.modules.engine.models.Timestamp import Timestamp
from cognee.modules.engine.models.Interval import Interval
from cognee.tasks.storage import add_data_points
from uuid import uuid4

async def create_historical_timeline():
    """Create events and timeline for historical knowledge graph."""

    # Create people
    person_type = EntityType(name="Person", description="A historical figure")
    churchill = Entity(
        id=uuid4(),
        name="Winston Churchill",
        is_a=person_type,
        description="British Prime Minister during WWII"
    )

    roosevelt = Entity(
        id=uuid4(),
        name="Franklin D. Roosevelt",
        is_a=person_type,
        description="US President during WWII"
    )

    # Create events
    wwii_event = Event(
        id=uuid4(),
        name="World War II",
        description="Global military conflict",
        during=Interval(
            start="1939-09-01",
            end="1945-09-02"
        ),
        location="Global",
        attributes={
            "casualties": "70-85 million",
            "participants": ["Allies", "Axis"]
        }
    )

    normandy_event = Event(
        id=uuid4(),
        name="D-Day - Operation Overlord",
        description="Allied invasion of Normandy",
        at=Timestamp(
            value="1944-06-06",
            precision="day"
        ),
        location="Normandy, France",
        attributes={
            "commander": "Dwight Eisenhower",
            "troops": "156,000+"
        }
    )

    # Store all
    data_points = [person_type, churchill, roosevelt, wwii_event, normandy_event]
    await add_data_points(data_points)

    print("✅ Historical timeline created")
    print(f"  - {wwii_event.name}: {wwii_event.during.start} to {wwii_event.during.end}")
    print(f"  - {normandy_event.name}: {normandy_event.at.value}")

asyncio.run(create_historical_timeline())
```

---

## Example 5: Web Scraping with DataPoints

```python
import asyncio
from cognee.tasks.web_scraper.models import WebSite, WebPage, ScrapingJob
from cognee.tasks.storage import add_data_points
from datetime import datetime
from uuid import uuid4

async def setup_web_scraping():
    """Configure web scraping with DataPoints."""

    # Create website entry
    website = WebSite(
        id=uuid4(),
        name="TechNews Daily",
        base_url="https://technewsdaily.com",
        robots_txt="/robots.txt",
        crawl_delay=1.0,
        last_crawled=datetime.now(),
        page_count=0,
        scraping_config={
            "css_rules": {
                "title": ".headline",
                "author": ".byline",
                "content": "article.content"
            },
            "follow_links": True,
            "max_depth": 2
        },
        description="Tech news and analysis website"
    )

    # Create scraping job
    scraping_job = ScrapingJob(
        id=uuid4(),
        name="Daily Tech News Scrape",
        urls=[
            "https://technewsdaily.com/news",
            "https://technewsdaily.com/reviews"
        ],
        schedule="0 8 * * *",  # 8 AM daily
        status="active",
        last_run=None,
        next_run=datetime.now(),
        description="Automated daily scraping of tech news"
    )

    # Create sample scraped page
    scraped_page = WebPage(
        id=uuid4(),
        name="AI Reaches New Milestone",
        content="<html><article>...</article></html>",
        content_hash="abc123def456",
        scraped_at=datetime.now(),
        last_modified=datetime.now(),
        status_code=200,
        content_type="text/html",
        page_size=15234,
        extraction_rules={"title": ".headline"},
        description="Article about recent AI developments"
    )

    # Store configuration
    await add_data_points([website, scraping_job, scraped_page])
    print("✅ Web scraping configured and ready to execute")

asyncio.run(setup_web_scraping())
```

---

## Example 6: Code Analysis with DataPoints

```python
import asyncio
from cognee.shared.CodeGraphEntities import (
    Repository, CodeFile, FunctionDefinition,
    ClassDefinition, ImportStatement
)
from cognee.tasks.storage import add_data_points
from uuid import uuid4

async def analyze_codebase():
    """Create knowledge graph of source code."""

    # Repository
    repo = Repository(
        id=uuid4(),
        path="/home/user/projects/my_app"
    )

    # Import statement
    import_stmt = ImportStatement(
        id=uuid4(),
        name="pandas",
        module="pandas",
        start_point=(1, 0),
        end_point=(1, 15),
        source_code="import pandas as pd"
    )

    # Class definition
    class_def = ClassDefinition(
        id=uuid4(),
        name="DataProcessor",
        start_point=(10, 0),
        end_point=(45, 0),
        source_code="class DataProcessor:\n    def __init__(self): pass",
        file_path="/home/user/projects/my_app/processor.py"
    )

    # Function definitions
    func1 = FunctionDefinition(
        id=uuid4(),
        name="load_data",
        start_point=(12, 4),
        end_point=(20, 4),
        source_code="def load_data(path): return pd.read_csv(path)",
        file_path="/home/user/projects/my_app/processor.py"
    )

    func2 = FunctionDefinition(
        id=uuid4(),
        name="process",
        start_point=(22, 4),
        end_point=(35, 4),
        source_code="def process(self, data): return data.dropna()",
        file_path="/home/user/projects/my_app/processor.py"
    )

    # Code file
    code_file = CodeFile(
        id=uuid4(),
        name="processor.py",
        file_path="/home/user/projects/my_app/processor.py",
        language="python",
        part_of=repo,
        depends_on=[import_stmt],
        provides_class_definition=[class_def],
        provides_function_definition=[func1, func2]
    )

    # Store analysis
    data_points = [repo, import_stmt, class_def, func1, func2, code_file]
    await add_data_points(data_points)

    print("✅ Code analysis stored")
    print(f"  - Repository: {repo.path}")
    print(f"  - File: {code_file.name}")
    print(f"  - Classes: {len([class_def])}")
    print(f"  - Functions: {len([func1, func2])}")

asyncio.run(analyze_codebase())
```

---

## Example 7: Creating Document Summaries

```python
import asyncio
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.data.processing.document_types import TextDocument
from cognee.tasks.summarization.models import TextSummary
from cognee.tasks.storage import add_data_points
from uuid import uuid5, uuid4

async def create_document_summaries(chunks: list):
    """Generate and store summaries for document chunks."""

    summaries = []
    for i, chunk in enumerate(chunks):
        # Create deterministic ID for summary
        summary_id = uuid5(chunk.id, "TextSummary")

        # Create summary (in real app, use LLM to generate)
        summary = TextSummary(
            id=summary_id,
            made_from=chunk,
            text=f"Summary of chunk {i+1}: {chunk.text[:100]}..."
        )
        summaries.append(summary)

    # Store summaries
    await add_data_points(summaries)
    print(f"✅ Created {len(summaries)} summaries")
    return summaries

# Usage
chunks = [
    DocumentChunk(
        id=uuid4(),
        text="Machine learning enables computers to learn from data...",
        chunk_size=128,
        chunk_index=0,
        cut_type="paragraph",
        is_part_of=TextDocument(
            name="test.txt",
            raw_data_location="./test.txt"
        )
    )
]

asyncio.run(create_document_summaries(chunks))
```

---

## Example 8: Database Schema Introspection

```python
import asyncio
from cognee.tasks.schema.models import DatabaseSchema, SchemaTable, SchemaRelationship
from cognee.tasks.storage import add_data_points
from uuid import uuid4

async def document_database_schema():
    """Create knowledge graph of database schema."""

    # Database schema
    schema = DatabaseSchema(
        id=uuid4(),
        name="ecommerce_db",
        database_type="postgresql",
        tables="[Table(name='users', columns=[...]), Table(name='orders', ...)]",
        sample_data="Sample data here...",
        description="E-commerce application database"
    )

    # Tables
    users_table = SchemaTable(
        id=uuid4(),
        name="users",
        columns="id INT PRIMARY KEY, name VARCHAR(255), email VARCHAR(255)",
        primary_key="id",
        foreign_keys="None",
        sample_rows="(1, 'John Doe', 'john@example.com')",
        row_count_estimate=1000,
        description="Stores user account information"
    )

    orders_table = SchemaTable(
        id=uuid4(),
        name="orders",
        columns="id INT PRIMARY KEY, user_id INT, total DECIMAL",
        primary_key="id",
        foreign_keys="user_id -> users.id",
        sample_rows="(1, 1, 99.99)",
        row_count_estimate=5000,
        description="Stores customer orders"
    )

    # Relationship
    user_orders_rel = SchemaRelationship(
        id=uuid4(),
        name="user_orders",
        source_table="users",
        target_table="orders",
        relationship_type="one_to_many",
        source_column="id",
        target_column="user_id",
        description="One user has many orders"
    )

    # Store schema
    data_points = [schema, users_table, orders_table, user_orders_rel]
    await add_data_points(data_points)

    print("✅ Database schema documented")
    print(f"  - Database: {schema.name}")
    print(f"  - Tables: {users_table.name}, {orders_table.name}")
    print(f"  - Relationship: {user_orders_rel.description}")

asyncio.run(document_database_schema())
```

---

## Example 9: Feedback Enrichment

```python
import asyncio
from cognee.tasks.feedback.models import FeedbackEnrichment
from cognee.modules.engine.models import Entity, NodeSet
from cognee.tasks.storage import add_data_points
from uuid import uuid4

async def capture_user_feedback():
    """Store user feedback to improve knowledge graph."""

    # Create feedback
    feedback = FeedbackEnrichment(
        id=uuid4(),
        text="Albert Einstein was a theoretical physicist",
        question="What was Albert Einstein's profession?",
        original_answer="He was a scientist",
        improved_answer="He was a theoretical physicist specializing in relativity",
        feedback_id=uuid4(),
        interaction_id=uuid4(),
        context="User corrected AI's understanding of Einstein's specialty",
        feedback_text="Need more specific information about his field",
        new_context="Einstein's research focused on theoretical physics and relativity",
        explanation="Original answer was too vague. Should specify theoretical physics."
    )

    # Store feedback
    await add_data_points([feedback])
    print("✅ User feedback captured and stored")
    print(f"  Question: {feedback.question}")
    print(f"  Improvement: {feedback.original_answer} → {feedback.improved_answer}")

asyncio.run(capture_user_feedback())
```

---

## Example 10: Complete Multi-Step Workflow

```python
import asyncio
from cognee.modules.data.processing.document_types import TextDocument
from cognee.modules.chunking.models import DocumentChunk
from cognee.modules.engine.models import Entity, EntityType
from cognee.modules.engine.models.Edge import Edge
from cognee.tasks.storage import add_data_points
import cognee
from uuid import uuid4

async def complete_knowledge_workflow():
    """Full workflow: document → chunks → entities → graph."""

    print("Step 1: Adding documents...")
    doc = TextDocument(
        name="science_article.txt",
        raw_data_location="./article.txt"
    )

    await cognee.add(data=doc, dataset_name="science")

    print("Step 2: Building knowledge graph...")
    result = await cognee.cognify(
        datasets=["science"],
        run_in_background=False
    )

    print(f"Step 3: Results")
    print(f"  ✅ Entities extracted: {result.entity_count}")
    print(f"  ✅ Relationships found: {result.relationship_count}")

    print("Step 4: Searching knowledge graph...")
    search_results = await cognee.search(
        query_text="scientific discoveries and breakthroughs",
        top_k=5
    )

    print(f"  ✅ Found {len(search_results)} relevant results")

    for i, result in enumerate(search_results[:3]):
        print(f"\n  Result {i+1}:")
        print(f"    - Type: {result.data[0].type}")
        print(f"    - Content: {str(result.data[0])[:100]}...")

asyncio.run(complete_knowledge_workflow())
```

---

## Key Patterns Summary

### Pattern 1: Always Set ID if Creating Manually

```python
from uuid import uuid4, uuid5

# Random ID
entity = Entity(id=uuid4(), ...)

# Deterministic ID (useful for summaries)
summary_id = uuid5(chunk.id, "TextSummary")
```

### Pattern 2: Use Index Fields Wisely

```python
# Only index fields you want to search
metadata = {
    "index_fields": ["name", "description"]  # These get embedded
    # Other fields stay as properties
}
```

### Pattern 3: Relationships with Edge

```python
# Edge for weighted relationships
has_written: (
    Edge(
        weight=0.9,
        relationship_type="authored",
        properties={"year": 2024}
    ),
    Publication
)
```

### Pattern 4: Batch Operations

```python
# Always add multiple points together for efficiency
await add_data_points([entity1, entity2, entity3, chunk1, chunk2])
```

---

## Testing Your DataPoints

```python
# Verify DataPoint creation
entity = Entity(name="Test", is_a=None, description="Test entity")
assert entity.id is not None
assert entity.created_at is not None
assert entity.type == "Entity"
print("✅ DataPoint created successfully")
```

---

## Next Steps

1. **Extend with Custom DataPoints** - Inherit from DataPoint for your domain
2. **Use with LLM Tasks** - Feed DataPoints to LLM tasks for enrichment
3. **Build Domain-Specific Graphs** - Create specialized knowledge graphs
4. **Integrate with External Data** - Load from APIs, databases, files
