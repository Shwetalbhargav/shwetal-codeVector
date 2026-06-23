import base64
import json
from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import HTTPException


CURSOR_VERSION = 1


def _encode(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _decode(cursor: str) -> dict[str, Any]:
    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        payload = json.loads(raw.decode("utf-8"))
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid cursor") from exc

    if payload.get("v") != CURSOR_VERSION:
        raise HTTPException(status_code=400, detail="Unsupported cursor version")
    return payload


def encode_cursor(
    *,
    anchor_created_at: datetime,
    anchor_id: UUID,
    last_created_at: datetime | None,
    last_id: UUID | None,
    category: str | None,
) -> str:
    return _encode(
        {
            "v": CURSOR_VERSION,
            "anchor_created_at": anchor_created_at.isoformat(),
            "anchor_id": str(anchor_id),
            "last_created_at": last_created_at.isoformat() if last_created_at else None,
            "last_id": str(last_id) if last_id else None,
            "category": category,
        }
    )


def decode_cursor(cursor: str) -> dict[str, Any]:
    payload = _decode(cursor)
    return {
        "anchor_created_at": datetime.fromisoformat(payload["anchor_created_at"]),
        "anchor_id": UUID(payload["anchor_id"]),
        "last_created_at": datetime.fromisoformat(payload["last_created_at"])
        if payload.get("last_created_at")
        else None,
        "last_id": UUID(payload["last_id"]) if payload.get("last_id") else None,
        "category": payload.get("category"),
    }
