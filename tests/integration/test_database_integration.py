
from sqlalchemy import select, func, delete
from sqlalchemy.orm import selectinload

from backend.database.connection import SessionLocal
from backend.database.models.programme import Programme
from backend.database.models.knowledge_base.models import (
    UniversityDocuments,
    DocumentChunks,
    DocumentEmbeddings
)


with SessionLocal() as db:

    try:
        # ------------------------------------------------
        # 1. Existing table count verification
        # ------------------------------------------------

        programme_count = db.scalar(
            select(func.count()).select_from(Programme)
        )

        document_count = db.scalar(
            select(func.count()).select_from(UniversityDocuments)
        )

        chunk_count = db.scalar(
            select(func.count()).select_from(DocumentChunks)
        )

        embedding_count = db.scalar(
            select(func.count()).select_from(DocumentEmbeddings)
        )

        print("\n--- Existing Database Records ---")
        print("Programmes:", programme_count)
        print("University Documents:", document_count)
        print("Document Chunks:", chunk_count)
        print("Document Embeddings:", embedding_count)

        # ------------------------------------------------
        # 2. Create temporary document and chunk
        # ------------------------------------------------

        document = UniversityDocuments(
            file_name="test_document.pdf",
            file_path="test/test_document.pdf",
            document_type="PDF"
        )

        chunk = DocumentChunks(
            chunk_text="This is a temporary test chunk.",
            chunk_index=0
        )

        embedding = DocumentEmbeddings(
            embedding=[0.0] * 384
        )

        # Establish ORM relationships
        chunk.document_embeddings = embedding
        document.document_chunks.append(chunk)

        db.add(document)
        db.flush()

        document_id = document.id

        print("\n--- Temporary Records Created ---")
        print("Document ID:", document.id)
        print("Chunk ID:", chunk.id)
        print("Embedding ID:", embedding.id)

        # ------------------------------------------------
        # 3. Verify ORM relationship navigation
        # ------------------------------------------------

        db.expire_all()

        saved_document = db.scalars(
            select(UniversityDocuments)
            .options(
                selectinload(
                    UniversityDocuments.document_chunks
                ).selectinload(
                    DocumentChunks.document_embeddings
                )
            )
            .where(UniversityDocuments.id == document_id)
        ).first()

        print("\n--- ORM Relationship Verification ---")

        print("Document:", saved_document.file_name)

        for saved_chunk in saved_document.document_chunks:

            print("Chunk:", saved_chunk.chunk_text)

            print(
                "Embedding dimensions:",
                len(saved_chunk.document_embeddings.embedding)
            )

        # ------------------------------------------------
        # 4. Verify PostgreSQL cascade deletion
        # ------------------------------------------------

        db.execute(
            delete(UniversityDocuments)
            .where(UniversityDocuments.id == document_id)
            .execution_options(synchronize_session=False)
        )

        remaining_documents = db.scalar(
            select(func.count())
            .select_from(UniversityDocuments)
            .where(UniversityDocuments.id == document_id)
        )

        remaining_chunks = db.scalar(
            select(func.count())
            .select_from(DocumentChunks)
            .where(DocumentChunks.document_id == chunk.id)
        )

        remaining_embeddings = db.scalar(
            select(func.count())
            .select_from(DocumentEmbeddings)
            .where(DocumentEmbeddings.chunk_id == chunk.id)
        )

        print("\n--- Cascade Deletion Verification ---")
        print("Remaining Documents:", remaining_documents)
        print("Remaining Chunks:", remaining_chunks)
        print("Remaining Embeddings:", remaining_embeddings)

    finally:
        # Roll back all temporary changes
        db.rollback()

        print("\nTransaction rolled back.")
