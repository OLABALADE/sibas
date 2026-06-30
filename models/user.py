"""User and authentication data access helpers."""

from __future__ import annotations

from typing import Any

from db.connection import execute, fetch_all, fetch_one


def get_user_by_username(username: str) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT Username, Password, Role, MatricNumber, LecturerID
		FROM UserAccount
		WHERE Username = %s
		""",
		(username,),
	)


def get_user_by_role(role: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT Username, Role, MatricNumber, LecturerID
		FROM UserAccount
		WHERE Role = %s
		ORDER BY Username
		""",
		(role,),
	)


def create_user(
	username: str,
	password: str,
	role: str,
	matric_number: str | None = None,
	lecturer_id: str | None = None,
) -> int:
	return execute(
		"""
		INSERT INTO UserAccount (Username, Password, Role, MatricNumber, LecturerID)
		VALUES (%s, %s, %s, %s, %s)
		""",
		(username, password, role, matric_number, lecturer_id),
	)


def update_password(username: str, password: str) -> int:
	return execute(
		"""
		UPDATE UserAccount
		SET Password = %s
		WHERE Username = %s
		""",
		(password, username),
	)


def delete_user(username: str) -> int:
	return execute(
		"""
		DELETE FROM UserAccount
		WHERE Username = %s
		""",
		(username,),
	)


def authenticate_user(username: str, password: str) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT Username, Password, Role, MatricNumber, LecturerID
		FROM UserAccount
		WHERE Username = %s AND Password = %s
		""",
		(username, password),
	)

def get_all_users() -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT Username, Role, MatricNumber, LecturerID
		FROM UserAccount
		ORDER BY Role,Username
		""",
	)