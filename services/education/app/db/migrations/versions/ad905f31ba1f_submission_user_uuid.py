"""Store the Auth user's UUID on each submission.

For existing submissions, supply a JSON object mapping legacy submitter IDs
to Auth UUIDs with `alembic -x submitter_map=/path/to/map.json upgrade head`.
Downgrade uses the same file in reverse. Empty tables need no mapping.
"""

import json
from pathlib import Path
from uuid import UUID

from alembic import context, op
import sqlalchemy as sa

revision = "ad905f31ba1f"
down_revision = "916dade13549"
branch_labels = None
depends_on = None


def _convert_submitters(*, reverse: bool) -> None:
    path = context.get_x_argument(as_dictionary=True).get("submitter_map")
    raw = json.loads(Path(path).read_text(encoding="utf-8")) if path else {}
    mapping = {str(int(key)): str(UUID(value)) for key, value in raw.items()}
    if len(mapping) != len(raw) or len(set(mapping.values())) != len(mapping):
        raise ValueError("Submitter IDs and Auth UUIDs must be one-to-one")

    source, target = sa.Integer(), sa.Uuid()
    if reverse:
        mapping = {value: key for key, value in mapping.items()}
        source, target = target, source

    # Only canonical integers and UUIDs enter the SQL literal. A student's ID
    # cannot identify the submitter when someone else uploaded the work.
    lookup = f"'{json.dumps(mapping)}'::jsonb ->> submitted_by_user_id::text"
    op.execute(f"""
        DO $$
        BEGIN
            IF EXISTS (SELECT FROM submitted_tasks WHERE ({lookup}) IS NULL) THEN
                RAISE EXCEPTION 'Missing submitter IDs. Supply a complete mapping '
                                'with -x submitter_map=/path/to/map.json';
            END IF;
        END $$;
    """)
    op.alter_column(
        "submitted_tasks",
        "submitted_by_user_id",
        existing_type=source,
        type_=target,
        existing_nullable=False,
        postgresql_using=f"({lookup})::{'integer' if reverse else 'uuid'}",
    )


def upgrade() -> None:
    _convert_submitters(reverse=False)


def downgrade() -> None:
    _convert_submitters(reverse=True)
