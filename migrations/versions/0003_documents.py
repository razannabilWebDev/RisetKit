"""Documents, page-aware text, chunks, jobs and evidence.

Revision ID: 0003_documents
Revises: 0002_papers
Create Date: 2026-12-05

Original PDFs stay on local disk under RISETKIT_DATA_DIR. PostgreSQL stores
metadata, extracted text, chunks, job state and evidence references.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0003_documents"
down_revision = "0002_papers"
branch_labels = None
depends_on = None

_DOC_STATUS = sa.Enum(
    "queued", "processing", "ready", "failed", name="document_status"
)
_JOB_STATUS = sa.Enum(
    "queued", "running", "succeeded", "failed", "cancelled", name="job_status"
)
_EVIDENCE_STATUS = sa.Enum(
    "verified", "partially_verified", "unverified", name="evidence_status"
)


def upgrade() -> None:
    op.create_table(
        "documents",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("paper_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("original_filename", sa.String(length=512), nullable=False),
        sa.Column("storage_key", sa.String(length=255), nullable=False, unique=True),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("mime_type", sa.String(length=128), nullable=False),
        sa.Column("size_bytes", sa.BigInteger(), nullable=False),
        sa.Column("status", _DOC_STATUS, nullable=False, server_default="queued"),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_documents_project", "documents", ["project_id", "created_at"])

    op.create_table(
        "document_pages",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "document_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("extracted_text", sa.Text(), nullable=False),
        sa.UniqueConstraint("document_id", "page_number", name="uq_page_per_document"),
    )
    op.create_index(
        "ix_document_pages_document", "document_pages", ["document_id", "page_number"]
    )

    op.create_table(
        "document_chunks",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "document_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("char_start", sa.Integer(), nullable=False),
        sa.Column("char_end", sa.Integer(), nullable=False),
        sa.UniqueConstraint(
            "document_id", "page_number", "chunk_index", name="uq_chunk_per_page"
        ),
    )
    op.create_index(
        "ix_document_chunks_document",
        "document_chunks",
        ["document_id", "page_number"],
    )

    op.create_table(
        "research_jobs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("job_type", sa.String(length=64), nullable=False),
        sa.Column("status", _JOB_STATUS, nullable=False, server_default="queued"),
        sa.Column("input_json", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("result_json", sa.JSON(), nullable=True),
        sa.Column("error_code", sa.String(length=128), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_research_jobs_project", "research_jobs", ["project_id"])

    op.create_table(
        "evidence",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "document_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("documents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "chunk_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("document_chunks.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("quote", sa.Text(), nullable=False),
        sa.Column("source_hash", sa.String(length=64), nullable=False),
        sa.Column(
            "status", _EVIDENCE_STATUS, nullable=False, server_default="verified"
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_evidence_project", "evidence", ["project_id"])
    op.create_index("ix_evidence_document", "evidence", ["document_id"])


def downgrade() -> None:
    op.drop_index("ix_evidence_document", table_name="evidence")
    op.drop_index("ix_evidence_project", table_name="evidence")
    op.drop_table("evidence")
    op.drop_index("ix_research_jobs_project", table_name="research_jobs")
    op.drop_table("research_jobs")
    op.drop_index("ix_document_chunks_document", table_name="document_chunks")
    op.drop_table("document_chunks")
    op.drop_index("ix_document_pages_document", table_name="document_pages")
    op.drop_table("document_pages")
    op.drop_index("ix_documents_project", table_name="documents")
    op.drop_table("documents")
    _DOC_STATUS.drop(op.get_bind(), checkfirst=True)
    _JOB_STATUS.drop(op.get_bind(), checkfirst=True)
    _EVIDENCE_STATUS.drop(op.get_bind(), checkfirst=True)
