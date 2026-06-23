from datetime import UTC, datetime
from uuid import uuid4

import pytest
from fastapi import HTTPException

from app.cursor import decode_cursor, encode_cursor


def test_cursor_roundtrip_preserves_snapshot_and_position():
    anchor_id = uuid4()
    last_id = uuid4()
    now = datetime.now(UTC)

    cursor = encode_cursor(
        anchor_created_at=now,
        anchor_id=anchor_id,
        last_created_at=now,
        last_id=last_id,
        category="electronics",
    )

    state = decode_cursor(cursor)

    assert state["anchor_created_at"] == now
    assert state["anchor_id"] == anchor_id
    assert state["last_created_at"] == now
    assert state["last_id"] == last_id
    assert state["category"] == "electronics"


def test_invalid_cursor_returns_bad_request():
    with pytest.raises(HTTPException) as exc_info:
        decode_cursor("not-a-real-cursor")

    assert exc_info.value.status_code == 400
