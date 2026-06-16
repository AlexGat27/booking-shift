"""seed data

Revision ID: 002
Revises: 001
Create Date: 2026-06-16

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.auth import hash_password
from app.seed import ROOMS, USERS

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    conn = op.get_bind()

    if conn.execute(sa.text("SELECT 1 FROM users LIMIT 1")).first():
        return

    for login, password, role in USERS:
        conn.execute(
            sa.text(
                "INSERT INTO users (login, password_hash, role) "
                "VALUES (:login, :password_hash, :role)"
            ),
            {"login": login, "password_hash": hash_password(password), "role": role.value},
        )

    for room_name, slots in ROOMS:
        room_id = conn.execute(
            sa.text("INSERT INTO rooms (name) VALUES (:name) RETURNING id"),
            {"name": room_name},
        ).scalar_one()

        for start, end in slots:
            conn.execute(
                sa.text(
                    "INSERT INTO time_slots (room_id, start_time, end_time) "
                    "VALUES (:room_id, :start_time, :end_time)"
                ),
                {"room_id": room_id, "start_time": start, "end_time": end},
            )


def downgrade() -> None:
    conn = op.get_bind()

    for room_name, _ in reversed(ROOMS):
        conn.execute(
            sa.text(
                "DELETE FROM time_slots WHERE room_id IN "
                "(SELECT id FROM rooms WHERE name = :name)"
            ),
            {"name": room_name},
        )
        conn.execute(sa.text("DELETE FROM rooms WHERE name = :name"), {"name": room_name})

    for login, _, _ in USERS:
        conn.execute(sa.text("DELETE FROM users WHERE login = :login"), {"login": login})
