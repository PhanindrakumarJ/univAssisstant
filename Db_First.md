# DB Schema
1. university_documents

CREATE TABLE university_documents (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    file_name VARCHAR(255) NOT NULL,xt TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_d
    file_path VARCHAR(500) NOT NULL,
    document_type VARCHAR(100) NOT NULL,
    uploaded_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);

2. document_chunks

CREATE TABLE document_chunks (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    document_id BIGINT NOT NULL
        REFERENCES university_documents(id)
        ON DELETE CASCADE,

    chunk_text TEXT NOT NULL,

    chunk_index INTEGER NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_document_chunk_index
        UNIQUE (document_id, chunk_index)
);

3. document_embeddings

CREATE TABLE document_embeddings (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    chunk_id BIGINT NOT NULL
        REFERENCES document_chunks(id)
        ON DELETE CASCADE,

    embedding VECTOR(384) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT uq_document_embedding_chunk
        UNIQUE (chunk_id)
);

# notes:

1. GENERATED ALWAYS AS IDENTITY, with all these 3 only, we can prevent accidental ID injections
and can make the db handle ID generations, while

Definition	                      Automatic ID	                 Manual ID insertion
GENERATED  ALWAYS AS IDENTITY	     Yes	              No, unless explicitly overridden
GENERATED  BY DEFAULT AS IDENTITY	 Yes	                            Yes
GENERATED  AS IDENTITY	             Yes	                Yes (defaults to BY DEFAULT)
BIGINT PRIMARY KEY	                 No	                                Yes

2. You cannot exclude ONLY Identity as it will be a syntax errors with others being included(generated,always)