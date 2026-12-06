"""Provider metadata (no secrets) and persisted research answers.

Revision ID: 0004_answers
Revises: 0003_documents
Create Date: 2026-12-06

API keys are read from environment/config on the server only. This table holds
non-secret configuration metadata and an audit record of generated answers.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa

revision = "0004_answers"
down_revision = "0003_documents"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "provider_configs",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("base_url", sa.String(length=512), nullable=True),
        sa.Column("timeout_seconds", sa.Integer(), nullable=False, server_default="30"),
        sa.Column("max_output_tokens", sa.Integer(), nullable=True),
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
    op.create_index("ix_provider_configs_provider", "provider_configs", ["provider"])

    op.create_table(
        "research_answers",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(as_uuid=True),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("question", sa.Text(), nullable=False),
        sa.Column("answer_json", sa.JSON(), nullable=False),
        sa.Column("provider", sa.String(length=64), nullable=False),
        sa.Column("model", sa.String(length=128), nullable=False),
        sa.Column("abstained", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_research_answers_project", "research_answers", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_research_answers_project", table_name="research_answers")
    op.drop_table("research_answers")
    op.drop_index("ix_provider_configs_provider", table_name="provider_configs")
    op.drop_table("provider_configs")
