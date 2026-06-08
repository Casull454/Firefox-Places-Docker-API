import os
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager


DATABASE_PATH = os.getenv("DATABASE_PATH", "/app/data/places.sqlite")


def dict_factory(cursor: sqlite3.Cursor, row: sqlite3.Row) -> dict:
    return {column[0]: row[index] for index, column in enumerate(cursor.description)}


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(f"file:{DATABASE_PATH}?mode=ro", uri=True)
    connection.row_factory = dict_factory
    try:
        yield connection
    finally:
        connection.close()

