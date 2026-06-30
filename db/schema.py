from __future__ import annotations

from pathlib import Path

from db.connection import get_connection


SCHEMA_FILE = Path(__file__).resolve().parent.parent / "sql" / "sibas_schema.sql"


def load_schema_sql() -> str:
	
	return SCHEMA_FILE.read_text(encoding="utf-8")


def initialize_database() -> None:
	schema_sql = load_schema_sql()
	connection = get_connection(dict_cursor=False)
	try:
		with connection.cursor() as cursor:
			cursor.execute(schema_sql)
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		connection.close()


def schema_exists() -> bool:
	# Check whether the schema file is available in the workspace.

	return SCHEMA_FILE.exists()
