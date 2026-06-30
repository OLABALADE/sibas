"""Student data access helpers."""

from __future__ import annotations

from typing import Any, Iterable

from db.connection import execute, execute_many, fetch_all, fetch_one, get_connection


def get_student_by_matric_number(matric_number: str) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName
		FROM Student
		WHERE MatricNumber = %s
		""",
		(matric_number,),
	)


def list_students() -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName
		FROM Student
		ORDER BY FullName
		""",
	)


def list_students_by_programme(programme_name: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName
		FROM Student
		WHERE ProgrammeName = %s
		ORDER BY FullName
		""",
		(programme_name,),
	)


def create_student(
	matric_number: str,
	full_name: str,
	email: str,
	level: str,
	programme_name: str | None,
	department_name: str | None,
) -> int:
	return execute(
		"""
		INSERT INTO Student (MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName)
		VALUES (%s, %s, %s, %s, %s, %s)
		""",
		(matric_number, full_name, email, level, programme_name, department_name),
	)


def update_student(
	matric_number: str,
	full_name: str,
	email: str,
	level: str,
	programme_name: str | None,
	department_name: str | None,
) -> int:
	return execute(
		"""
		UPDATE Student
		SET FullName = %s,
			Email = %s,
			Level = %s,
			ProgrammeName = %s,
			DepartmentName = %s
		WHERE MatricNumber = %s
		""",
		(full_name, email, level, programme_name, department_name, matric_number),
	)


def delete_student(matric_number: str) -> int:
	return execute(
		"""
		DELETE FROM Student
		WHERE MatricNumber = %s
		""",
		(matric_number,),
	)


def bulk_create_students(rows: Iterable[tuple[str, str, str, str, str | None, str | None]]) -> int:
	return execute_many(
		"""
		INSERT INTO Student (MatricNumber, FullName, Email, Level, ProgrammeName, DepartmentName)
		VALUES (%s, %s, %s, %s, %s, %s)
		""",
		list(rows),
	)


def create_student_enrollment(matric_number: str, course_code: str) -> int:
	return execute(
		"""
		INSERT INTO Enroll (CourseCode, MatricNumber, eligibilityOverride)
		VALUES (%s, %s, False)
		ON CONFLICT DO NOTHING
		""",
		(course_code, matric_number),
	)


def replace_student_enrollments(matric_number: str, course_codes: list[str]) -> None:
	connection = get_connection()
	try:
		with connection.cursor() as cursor:
			cursor.execute(
				"""
				DELETE FROM Enroll
				WHERE MatricNumber = %s
				""",
				(matric_number,),
			)
			if course_codes:
				cursor.executemany(
					"""
					INSERT INTO Enroll (CourseCode, MatricNumber, eligibilityOverride)
					VALUES (%s, %s, False)
					""",
					[(course_code, matric_number) for course_code in course_codes],
				)
		connection.commit()
	except Exception:
		connection.rollback()
		raise
	finally:
		from db.connection import release_connection

		release_connection(connection)
