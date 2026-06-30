from __future__ import annotations

import os
from contextlib import contextmanager
from typing import Any, Iterator

import psycopg2
from psycopg2.pool import SimpleConnectionPool
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv


load_dotenv()



def get_database_config() -> dict[str, Any]:
	database_url = os.getenv("DATABASE_URL")
	if database_url:
		return {"dsn": database_url}

	return {
		"host": os.getenv("DB_HOST", "localhost"),
		"port": os.getenv("DB_PORT", "5432"),
		"dbname": os.getenv("DB_NAME", "sibas"),
		"user": os.getenv("DB_USER", "postgres"),
		"password": os.getenv("DB_PASSWORD", "postgres"),
	}


def _build_pool_kwargs() -> dict[str, Any]:
	config = get_database_config()
	if "dsn" in config:
		return {"dsn": config["dsn"]}

	return config


_POOL = SimpleConnectionPool(1, 10, **_build_pool_kwargs())

def get_connection(*, dict_cursor: bool = True):


	connection = _POOL.getconn()
	connection.autocommit = False
	return connection


def release_connection(connection) -> None:
	#Return a connection to the shared pool.

	_POOL.putconn(connection)


@contextmanager
def get_cursor(*, dict_cursor: bool = True) -> Iterator[Any]:
	#Yield a cursor that automatically commits or rolls back

	connection = get_connection(dict_cursor=dict_cursor)
	cursor_factory = RealDictCursor if dict_cursor else None
	cursor = connection.cursor(cursor_factory=cursor_factory)
	try:
		yield cursor
		connection.commit()
	except Exception:
		if connection and not connection.closed:
			connection.rollback()
		raise
	finally:
		cursor.close()
		release_connection(connection)


def fetch_all(query: str, params: tuple[Any, ...] | None = None) -> list[dict[str, Any]]:
	#Return all rows from a parameterized query as dictionaries.

	with get_cursor(dict_cursor=True) as cursor:
		cursor.execute(query, params or ())
		rows = cursor.fetchall()
		return [dict(row) for row in rows]


def fetch_one(query: str, params: tuple[Any, ...] | None = None) -> dict[str, Any] | None:
	# Return a single row from a parameterized query as a dictionary.

	with get_cursor(dict_cursor=True) as cursor:
		cursor.execute(query, params or ())
		row = cursor.fetchone()
		return dict(row) if row else None


def execute(query: str, params: tuple[Any, ...] | None = None) -> int:
	# Execute a write query and return the affected row count.

	with get_cursor(dict_cursor=False) as cursor:
		cursor.execute(query, params or ())
		return cursor.rowcount


def execute_many(query: str, param_rows: list[tuple[Any, ...]]) -> int:
	# Execute a write query for many parameter rows.

	with get_cursor(dict_cursor=False) as cursor:
		cursor.executemany(query, param_rows)
		return cursor.rowcount
