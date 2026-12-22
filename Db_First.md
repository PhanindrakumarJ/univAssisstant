# Database-First Approach – SQLAlchemy & PostgreSQL

## 1. Overview

The Database-First approach starts with an existing database schema. Database tables, columns, relationships, constraints and data types are defined directly in PostgreSQL before generating their corresponding Python models.

In this project, SQLAlchemy models are generated from the existing PostgreSQL schema using `sqlacodegen`.

This approach is used for the University Knowledge Base module.

### Technology Stack

- PostgreSQL 18
- SQLAlchemy 2.x
- Psycopg 3
- sqlacodegen
- pgvector

## 2. Database-First Architecture

The implementation follows this workflow:

PostgreSQL Database
        |
        | Create tables using SQL
        v
Existing Database Schema
        |
        | SQLAlchemy Reflection
        v
sqlacodegen
        |
        | Generate declarative models
        v
Python SQLAlchemy Models
        |
        | Import models into application
        v
FastAPI Services / API Endpoints
        |
        v
SQLAlchemy Session
        |
        v
PostgreSQL Database


The database schema is the source of truth for this module.

Unlike the Code-First approach, Python models are generated from the existing database structure rather than being used to initially define the tables.

## 3. Knowledge Base Database Schema

Three PostgreSQL tables have been created for the initial document-processing and retrieval workflow.

### 3.1 University Documents

Table name: `university_documents`

Stores metadata about uploaded university documents.

```sql
CREATE TABLE university_documents (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    document_type VARCHAR(100) NOT NULL,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
```

| Column | Purpose |
|---|---|
| id | Unique document identifier |
| file_name | Original document filename |
| file_path | Location of the stored document |
| document_type | Document format or classification |
| uploaded_at | Document upload timestamp |
| is_active | Indicates whether the document is active |

The actual PDF or DOCX file is stored outside PostgreSQL. This table maintains its metadata and storage location.

### 3.2 Document Chunks

Table name: `document_chunks`

Stores extracted text divided into smaller sections (chunks).

```sql
CREATE TABLE document_chunks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id BIGINT NOT NULL
        REFERENCES university_documents(id)
        ON DELETE CASCADE,
    chunk_text TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_document_chunk_index
        UNIQUE (document_id, chunk_index)
);
```

| Column           |            Purpose                        |
|------------------|-------------------------------------------|
| id               | Unique chunk identifier                   |
| document_id      | References the original document          |
| chunk_text       | Extracted text belonging to the chunk     |
| chunk_index      | Position of the chunk within its document |
| created_at       | Chunk creation timestamp                  |


**Database constraints:**

- `document_id` references `university_documents.id`.
- `ON DELETE CASCADE` deletes dependent chunks when the parent document is deleted.
- `UNIQUE(document_id, chunk_index)` prevents duplicate chunk positions within the same document.

One document can contain multiple chunks.

### 3.3 Document Embeddings

Table name: `document_embeddings`

Stores vector representations generated from document chunks.

```sql
CREATE TABLE document_embeddings (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    chunk_id BIGINT NOT NULL
        REFERENCES document_chunks(id)
        ON DELETE CASCADE,
    embedding VECTOR(384) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_document_embedding_chunk
        UNIQUE (chunk_id)
);
```

| Column | Purpose |
|---|---|
| id | Unique embedding identifier |
| chunk_id | References the original text chunk |
| embedding | Stores the numerical vector representation |
| created_at | Embedding creation timestamp |

**Database constraints:**

- `chunk_id` references `document_chunks.id`.
- `ON DELETE CASCADE` deletes the corresponding embedding when its chunk is deleted.
- `UNIQUE(chunk_id)` enforces one embedding per chunk in the initial design.
- `VECTOR(384)` defines a vector with 384 dimensions.

The pgvector PostgreSQL extension must be installed before creating this table.

The 384-dimensional vector size corresponds to the selected `all-MiniLM-L6-v2` embedding model.

Embedding generation takes place in Python using the embedding model. PostgreSQL stores the resulting vector; it does not automatically generate embeddings from `chunk_text`.

### 3.4 Identity Column Strategy

All three knowledge-base tables use PostgreSQL `BIGINT GENERATED ALWAYS AS IDENTITY` for their primary keys.

Example:

```sql
id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY
```

This delegates primary-key generation to PostgreSQL and prevents ordinary INSERT statements from explicitly supplying identity values.

#### Identity Generation Modes

| Definition | Automatic ID generation | Manual ID insertion |
|---|---|---|
| `GENERATED ALWAYS AS IDENTITY` | Yes | Only with `OVERRIDING SYSTEM VALUE` |
| `GENERATED BY DEFAULT AS IDENTITY` | Yes | Yes |
| `BIGINT PRIMARY KEY` alone | No | Yes |

#### Why GENERATED ALWAYS Was Selected

- PostgreSQL manages ID generation.
- Application code does not need to supply primary-key values.
- Ordinary inserts cannot accidentally override generated IDs.
- Controlled explicit ID insertion remains possible for migration and restoration using `OVERRIDING SYSTEM VALUE`.

#### Identity Syntax

The identity declaration requires an explicit generation mode:

```sql
GENERATED ALWAYS AS IDENTITY
```

or:

```sql
GENERATED BY DEFAULT AS IDENTITY
```

`GENERATED AS IDENTITY` without either mode is not valid PostgreSQL identity syntax.

Identity columns do not guarantee gapless sequences. Failed inserts and deleted records can leave gaps in generated IDs.

## 4. Database Relationships

The three tables establish the following relationships:


university_documents
        |
        | One-to-Many
        |
        v
document_chunks
        |
        | One-to-One
        |
        v
document_embeddings


Relationship explanation:

1. One university document can contain multiple chunks.
2. Each chunk belongs to one university document.
3. Each chunk has at most one embedding in the current design.
4. Each embedding belongs to one chunk.

The foreign keys and unique constraints enforce these relationships at the database level.

## 5. SQLAlchemy Model Generation

### 5.1 Installation

Install the required packages in the active Python virtual environment:

`pip install sqlacodegen pgvector`

`sqlacodegen` is a database reverse-engineering utility that generates SQLAlchemy model definitions from an existing database schema.

SQLAlchemy reflection is used to inspect the database structure, including tables, columns, data types, foreign keys and constraints.

### 5.2 Model Generation Command

The following command was used to generate the knowledge-base models:

```sqlacodegen "postgresql+psycopg://DB_USER:DB_PASSWORD@DB_HOST:DB_PORT/DB_NAME" --generator declarative --tables university_documents,document_chunks,document_embeddings --outfile backend/database/models/knowledge_base/models.py```

Replace the connection placeholders with the actual PostgreSQL connection details.

**Command explanation:**

| Argument | Responsibility |
|---|---|
| `sqlacodegen` | Invokes the model-generation utility |
| Database URL | Defines the database and driver connection |
| `--generator declarative` | Generates SQLAlchemy declarative ORM classes |
| `--tables` | Restricts generation to the specified tables |
| `--outfile` | Defines the Python output file |

The command only reads the existing database schema and generates Python source code. It does not create or modify PostgreSQL tables.

### 5.3 Generator Types

sqlacodegen supports different model-generation styles, depending on the installed version.

| Generator | Description |
|---|---|
| declarative | Generates SQLAlchemy declarative ORM classes |
| dataclasses | Generates SQLAlchemy-integrated Python dataclass mappings |
| sqlmodels | Generates SQLModel classes |
| tables | Generates SQLAlchemy Core Table definitions |

The project uses `declarative` because the existing application already follows SQLAlchemy's declarative ORM approach.

The other generator styles are alternative representations, not additional database architectures.

### 5.4 Generated Model Structure

The generated knowledge-base models are organised separately from the Code-First models.

```text
backend/
└── database/
    └── models/
        ├── base.py
        ├── programme.py
        ├── eligibility_rule.py
        ├── registration.py
        ├── registration_document.py
        ├── refresh_session.py
        ├── university_setting.py
        │
        └── knowledge_base/
            ├── __init__.py
            └── models.py
```

The `knowledge_base/models.py` file contains:

- `UniversityDocuments`
- `DocumentChunks`
- `DocumentEmbeddings`

### 5.5 Separate Declarative Base

The DB-First models use a separate declarative Base class.

```python
from sqlalchemy.orm import DeclarativeBase


class KnowledgeBaseBase(DeclarativeBase):
    pass
```

All three generated models inherit from `KnowledgeBaseBase`.

```python
class UniversityDocuments(KnowledgeBaseBase):
    ...

class DocumentChunks(KnowledgeBaseBase):
    ...

class DocumentEmbeddings(KnowledgeBaseBase):
    ...
```

The existing Code-First models continue to use the original `Base` class.

**Reason for maintaining separate Base classes:**

SQLAlchemy declarative Base classes maintain their own metadata registries.

Separating the metadata keeps the Code-First and DB-First schema definitions independent. The existing Alembic configuration targets the Code-First metadata, so the knowledge-base tables are not automatically included in its migrations.

Both model groups can still be used by the same FastAPI application and can share a database connection and SQLAlchemy session when configured appropriately.

### 5.6 Package Imports

The knowledge-base package exposes the generated model classes through its own `__init__.py`.

```python
from backend.database.models.knowledge_base.models import (
    UniversityDocuments,
    DocumentChunks,
    DocumentEmbeddings,
)
```

These imports make the models accessible through the knowledge-base package.

The knowledge-base models should not be imported into the parent Code-First model package used by Alembic unless migration filtering is deliberately configured.

## 6. Database Access and Application Integration

The DB-First models are ordinary SQLAlchemy ORM mappings once generated.

They can be imported into FastAPI service or API modules and queried through SQLAlchemy sessions.

The two model groups do not require separate API endpoints merely because they use separate declarative Base classes.

The application can access:

- Code-First models for programmes, eligibility rules, registrations and authentication.
- DB-First models for university documents, document chunks and embeddings.

A single application workflow can use both model groups where required.

## 7. Document Processing and Embedding Workflow

The knowledge-base processing pipeline follows this sequence:

```text
University Document Upload
          |
          v
Store Original PDF / DOCX
          |
          v
Insert Document Metadata
          |
          v
Extract Document Text
          |
          v
Split Text into Chunks
          |
          v
Insert Document Chunks
          |
          v
Generate Embeddings in Python
          |
          v
Insert Vector Embeddings
          |
          v
Semantic Retrieval using pgvector
```

### 7.1 Document Metadata

The original file is stored in the configured file-storage location.

Its metadata is inserted into `university_documents`.

### 7.2 Text Extraction and Chunking

The application extracts readable text from supported documents.

The extracted text is divided into smaller sections and stored in `document_chunks`.

Each chunk maintains its parent document ID and its position within the document.

### 7.3 Embedding Generation

The selected embedding model converts each chunk into a numerical vector.

The generated vector is stored in `document_embeddings` using the corresponding `chunk_id`.

The vector dimension must match the PostgreSQL column definition.

### 7.4 Semantic Retrieval

At query time:

1. Convert the user's question into an embedding using the same embedding model.
2. Compare the query vector with stored vectors using pgvector.
3. Retrieve the nearest matching chunks.
4. Fetch their original text from `document_chunks`.
5. Supply the relevant text and user question to the generative model.
6. Generate a grounded response using the retrieved university information.

The embedding vector supports similarity retrieval; the original text remains necessary for generating readable answers.

## 8. Indexing and Query Performance

Primary keys and unique constraints create supporting B-tree indexes in PostgreSQL.

These indexes support operations such as:

- Finding a document by its ID.
- Finding chunks belonging to a document.
- Enforcing unique chunk positions.
- Finding an embedding by its chunk ID.

Vector similarity retrieval is a different workload.

For larger knowledge bases, pgvector supports approximate nearest-neighbour indexing techniques such as:

- HNSW
- IVFFlat

These can be evaluated when the knowledge base grows and semantic-search performance becomes important.

## 9. Code-First and Database-First Coexistence

The application uses both approaches within one PostgreSQL database.

| Aspect | Code-First | Database-First |
|---|---|---|
| Module | Admissions and authentication | University Knowledge Base |
| Schema definition | SQLAlchemy models | PostgreSQL SQL |
| Model creation | Manually defined | Generated using sqlacodegen |
| Migration ownership | Alembic | Database SQL scripts / controlled schema changes |
| Declarative Base | `Base` | `KnowledgeBaseBase` |
| Database | PostgreSQL | PostgreSQL |
| Application | FastAPI | FastAPI |

Separate declarative metadata does not require separate databases, database servers or FastAPI applications.

The two model groups can coexist in the same application while retaining their respective schema-management responsibilities.

## 10. Important Implementation Considerations

- PostgreSQL remains the source of truth for the DB-First knowledge-base schema.
- Changes to DB-First tables must be made deliberately in PostgreSQL and reflected in the corresponding Python models.
- Regenerating models should be done carefully because generated files can overwrite manual changes.
- The `VECTOR(384)` dimension must remain consistent with the embedding model.
- Foreign keys and unique constraints must be retained when regenerating models.
- File deletion and database deletion must be coordinated to avoid orphaned files.
- Database transactions should be used to keep related metadata, chunks and embedding changes consistent.
- The DB-First metadata must remain outside the Code-First Alembic migration target unless explicit migration filtering is configured.

---

**Current implementation status**

| Component | Status |
|---|---|
| PostgreSQL knowledge-base tables | Created |
| Primary keys and identity strategy | Implemented |
| Foreign keys and unique constraints | Implemented |
| pgvector extension | Installed |
| Vector column | Created with 384 dimensions |
| SQLAlchemy model generation | Completed |
| Separate knowledge-base package | Created |
| Separate declarative Base | Being integrated |
| FastAPI service integration | Pending |
| Document ingestion pipeline | Pending |
| Embedding generation pipeline | Pending |
| Semantic retrieval | Pending |