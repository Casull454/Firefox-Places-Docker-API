from datetime import UTC, datetime
from html import escape
from typing import Any

from app.database import get_connection


BOOKMARK_TYPE = 1
FOLDER_TYPE = 2
TAGS_FOLDER_ID = 4
DESCRIPTION_ANNO_ATTRIBUTE_ID = 1


def firefox_timestamp_to_iso(value: int | None) -> str | None:
    if value is None:
        return None

    # Firefox stores these bookmark timestamps as microseconds since 1970-01-01.
    return datetime.fromtimestamp(value / 1_000_000, tz=UTC).isoformat()


def _fetch_all(query: str, params: tuple[Any, ...] = ()) -> list[dict]:
    with get_connection() as connection:
        return list(connection.execute(query, params).fetchall())


def _fetch_one(query: str, params: tuple[Any, ...] = ()) -> dict | None:
    with get_connection() as connection:
        return connection.execute(query, params).fetchone()


def health() -> dict:
    with get_connection() as connection:
        row = connection.execute("SELECT COUNT(*) AS bookmark_count FROM moz_bookmarks").fetchone()
    return {"status": "ok", "bookmark_count": row["bookmark_count"]}


def list_tags() -> list[str]:
    rows = _fetch_all(
        """
        SELECT title
        FROM moz_bookmarks
        WHERE parent = ? AND title IS NOT NULL
        ORDER BY lower(title)
        """,
        (TAGS_FOLDER_ID,),
    )
    return [row["title"].lower() for row in rows]


def list_folder_items(folder_id: int) -> list[dict]:
    rows = _fetch_all(
        """
        SELECT
            b.id,
            b.title,
            b.type,
            b.fk AS place_id,
            p.url,
            b.dateAdded,
            b.lastModified
        FROM moz_bookmarks b
        LEFT JOIN moz_places p ON p.id = b.fk
        WHERE b.parent = ?
        ORDER BY b.position, b.id
        """,
        (folder_id,),
    )
    return [_shape_bookmark_row(row) for row in rows]


def get_bookmark(bookmark_id: int) -> dict | None:
    row = _fetch_one(
        """
        SELECT
            b.id,
            b.title,
            b.type,
            b.parent,
            b.position,
            b.fk AS place_id,
            p.url,
            p.description AS place_description,
            b.dateAdded,
            b.lastModified
        FROM moz_bookmarks b
        LEFT JOIN moz_places p ON p.id = b.fk
        WHERE b.id = ?
        """,
        (bookmark_id,),
    )
    if row is None:
        return None

    shaped = _shape_bookmark_row(row)
    shaped["parent"] = row["parent"]
    shaped["position"] = row["position"]
    shaped["description"] = get_description(bookmark_id)
    shaped["tags"] = get_bookmark_tags(bookmark_id)
    return shaped


def get_bookmark_tags(bookmark_id: int) -> list[str]:
    rows = _fetch_all(
        """
        SELECT tag.title
        FROM moz_bookmarks bookmark
        JOIN moz_bookmarks tagged_item ON tagged_item.fk = bookmark.fk
        JOIN moz_bookmarks tag ON tag.id = tagged_item.parent
        WHERE bookmark.id = ?
          AND bookmark.fk IS NOT NULL
          AND tagged_item.title IS NULL
          AND tag.title IS NOT NULL
        ORDER BY lower(tag.title)
        """,
        (bookmark_id,),
    )
    return [row["title"] for row in rows]


def get_description(bookmark_id: int) -> str | None:
    row = _fetch_one(
        """
        SELECT content
        FROM moz_items_annos
        WHERE item_id = ? AND anno_attribute_id = ?
        """,
        (bookmark_id, DESCRIPTION_ANNO_ATTRIBUTE_ID),
    )
    if row is None or row["content"] is None:
        return None
    return escape(str(row["content"]), quote=True)


def get_folder_last_modified(folder_id: int) -> dict:
    row = _fetch_one(
        """
        SELECT MAX(lastModified) AS last_modified
        FROM moz_bookmarks
        WHERE id = ? OR parent = ?
        """,
        (folder_id, folder_id),
    )
    raw = None if row is None else row["last_modified"]
    return {"folder_id": folder_id, "last_modified": firefox_timestamp_to_iso(raw)}


def search_bookmarks(q: str, limit: int = 25) -> list[dict]:
    rows = _fetch_all(
        """
        SELECT
            b.id,
            b.title,
            b.type,
            b.fk AS place_id,
            p.url,
            b.dateAdded,
            b.lastModified
        FROM moz_bookmarks b
        LEFT JOIN moz_places p ON p.id = b.fk
        WHERE b.type = ?
          AND (
            b.title LIKE '%' || ? || '%'
            OR p.url LIKE '%' || ? || '%'
          )
        ORDER BY b.lastModified DESC
        LIMIT ?
        """,
        (BOOKMARK_TYPE, q, q, limit),
    )
    return [_shape_bookmark_row(row) for row in rows]


def _shape_bookmark_row(row: dict) -> dict:
    item_type = "bookmark" if row["type"] == BOOKMARK_TYPE else "folder" if row["type"] == FOLDER_TYPE else "other"
    return {
        "id": row["id"],
        "title": row["title"],
        "type": item_type,
        "place_id": row.get("place_id"),
        "url": row.get("url"),
        "date_added": firefox_timestamp_to_iso(row.get("dateAdded")),
        "last_modified": firefox_timestamp_to_iso(row.get("lastModified")),
    }

