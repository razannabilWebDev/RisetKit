"""Papers and project-paper association.

Revision ID: 0002_papers
Revises: 0001_initial
Create Date: 2026-12-05

Source metadata is preserved; missing fields remain NULL. DOI is normalised
before storage so duplicate checks are deterministic.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0002_papers"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "papers",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("normalized_doi", sa.String(length=512), nullable=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("authors_json", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("year", sa.Integer(), nullable=True),
        sa.Column("venue", sa.Text(), nullable=True),
        sa.Column("abstract", sa.Text(), nullable=True),
        sa.Column("source", sa.String(length=64), nullable=False),
        sa.Column("source_id", sa.String(length=512), nullable=False),
        sa.Column("source_metadata_json", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column(
            "retrieved_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_papers_normalized_doi", "papers", ["normalized_doi"])
    op.create_index("ix_papers_source_source_id", "papers", ["source", "source_id"])
    op.create_unique_constraint(
        "uq_papers_source_record", "papers", ["source", "source_id"]
    )

    op.create_table(
        "project_papers",
        sa.Column("project_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("paper_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="saved"),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["project_id"], ["projects.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["paper_id"], ["papers.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("project_id", "paper_id"),
    )
    op.create_index(
        "ix_project_papers_project_created", "project_papers", ["project_id", "created_at"]
    )


def downgrade() -> None:
    op.drop_index("ix_project_papers_project_created", table_name="project_papers")
    op.drop_table("project_papers")
    op.drop_constraint("uq_papers_source_record", "papers", type_="unique")
    op.drop_index("ix_papers_source_source_id", table_name="papers")
    op.drop_index("ix_papers_normalized_doi", table_name="papers")
    op.drop_table("papers")
