import datetime

from pgvector.sqlalchemy.vector import VECTOR
from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKeyConstraint, Identity, Integer, PrimaryKeyConstraint, String, Text, UniqueConstraint, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class KnowledgeBaseBase(DeclarativeBase):
    pass


class UniversityDocuments(KnowledgeBaseBase):
    __tablename__ = 'university_documents'
    __table_args__ = (
        PrimaryKeyConstraint('id', name='university_documents_pkey'),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True, start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    document_type: Mapped[str] = mapped_column(String(100), nullable=False)
    uploaded_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text('true'))

    document_chunks: Mapped[list['DocumentChunks']] = relationship('DocumentChunks', back_populates='document')


class DocumentChunks(KnowledgeBaseBase):
    __tablename__ = 'document_chunks'
    __table_args__ = (
        ForeignKeyConstraint(['document_id'], ['university_documents.id'], ondelete='CASCADE', name='document_chunks_document_id_fkey'),
        PrimaryKeyConstraint('id', name='document_chunks_pkey'),
        UniqueConstraint('document_id', 'chunk_index', name='uq_document_chunk_index')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True, start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    document_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))

    document: Mapped['UniversityDocuments'] = relationship('UniversityDocuments', back_populates='document_chunks')
    document_embeddings: Mapped['DocumentEmbeddings'] = relationship('DocumentEmbeddings', uselist=False, back_populates='chunk')


class DocumentEmbeddings(KnowledgeBaseBase):
    __tablename__ = 'document_embeddings'
    __table_args__ = (
        ForeignKeyConstraint(['chunk_id'], ['document_chunks.id'], ondelete='CASCADE', name='document_embeddings_chunk_id_fkey'),
        PrimaryKeyConstraint('id', name='document_embeddings_pkey'),
        UniqueConstraint('chunk_id', name='uq_document_embedding_chunk')
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True, start=1, increment=1, minvalue=1, maxvalue=9223372036854775807, cycle=False, cache=1), primary_key=True, autoincrement=True)
    chunk_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    embedding: Mapped[object] = mapped_column(VECTOR(384), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(True), nullable=False, server_default=text('CURRENT_TIMESTAMP'))

    chunk: Mapped['DocumentChunks'] = relationship('DocumentChunks', back_populates='document_embeddings')
