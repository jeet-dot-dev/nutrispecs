import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


@contextmanager
def database_connection(
    path: Path,
    *,
    read_only: bool = False,
) -> Iterator[sqlite3.Connection]:
    if read_only:
        # Readiness checks must not recreate a missing database.
        connection = sqlite3.connect(f"{path.resolve().as_uri()}?mode=ro", uri=True)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path)

    connection.row_factory = sqlite3.Row
    with closing(connection), connection:
        yield connection


def initialize_database(path: Path) -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with database_connection(path) as connection:
        # Serialize migrations across simultaneous workers and roll back on failure.
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(schema)
        columns = {
            row["name"] for row in connection.execute("PRAGMA table_info(foods)")
        }
        migrations = {
            "source_food_name": "TEXT",
            "recipe_variant": "TEXT",
            "calories_min_per_100g": "REAL CHECK (calories_min_per_100g >= 0)",
            "calories_max_per_100g": """
                REAL CHECK (
                    (calories_min_per_100g IS NULL AND calories_max_per_100g IS NULL)
                    OR (
                        calories_min_per_100g IS NOT NULL
                        AND calories_max_per_100g IS NOT NULL
                        AND calories_per_100g BETWEEN
                            calories_min_per_100g AND calories_max_per_100g
                    )
                )
            """,
        }
        for column, definition in migrations.items():
            if column not in columns:
                connection.execute(
                    f"ALTER TABLE foods ADD COLUMN {column} {definition}"
                )
