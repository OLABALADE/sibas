"""Attendance session, record and audit helpers."""

from __future__ import annotations

from datetime import date, time
from typing import Any, Iterable

from db.connection import execute, execute_many, fetch_all, fetch_one


VALID_ATTENDANCE_STATUSES = {"Present", "Absent"}


def create_attendance_session(
	course_code: str,
	session_date: date,
	period: int,
	start_time: time,
	lecturer_id: str,
) -> int:
	return execute(
		"""
		INSERT INTO AttendanceSession (CourseCode, SessionDate, Period, StartTime, LecturerID)
		VALUES (%s, %s, %s, %s, %s)
		""",
		(course_code, session_date, period, start_time, lecturer_id),
	)


def get_attendance_session(course_code: str, session_date: date, period: int) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT CourseCode, SessionDate, Period, StartTime, LecturerID
		FROM AttendanceSession
		WHERE CourseCode = %s AND SessionDate = %s AND Period = %s
		""",
		(course_code, session_date, period),
	)


def list_attendance_sessions(course_code: str | None = None) -> list[dict[str, Any]]:
	if course_code:
		return fetch_all(
			"""
			SELECT CourseCode, SessionDate, Period, StartTime, LecturerID
			FROM AttendanceSession
			WHERE CourseCode = %s
			ORDER BY SessionDate DESC, Period DESC
			""",
			(course_code,),
		)

	return fetch_all(
		"""
		SELECT CourseCode, SessionDate, Period, StartTime, LecturerID
		FROM AttendanceSession
		ORDER BY SessionDate DESC, Period DESC
		""",
	)


def create_attendance_record(
	course_code: str,
	session_date: date,
	period: int,
	matric_number: str,
	attendance_status: str = "Absent",
) -> int:
	if attendance_status not in VALID_ATTENDANCE_STATUSES:
		raise ValueError("attendance_status must be either 'Present' or 'Absent'")

	return execute(
		"""
		INSERT INTO AttendanceRecord (
			CourseCode, SessionDate, Period, MatricNumber, AttendanceStatus
		)
		VALUES (%s, %s, %s, %s, %s)
		ON CONFLICT DO NOTHING
		""",
		(course_code, session_date, period, matric_number, attendance_status),
	)


def update_attendance_record(
	course_code: str,
	session_date: date,
	period: int,
	matric_number: str,
	attendance_status: str,
) -> int:
	if attendance_status not in VALID_ATTENDANCE_STATUSES:
		raise ValueError("attendance_status must be either 'Present' or 'Absent'")

	return execute(
		"""
		UPDATE AttendanceRecord
		SET AttendanceStatus = %s
		WHERE CourseCode = %s AND SessionDate = %s AND Period = %s AND MatricNumber = %s
		""",
		(attendance_status, course_code, session_date, period, matric_number),
	)


def delete_attendance_record(course_code: str, session_date: date, period: int, matric_number: str) -> int:
	return execute(
		"""
		DELETE FROM AttendanceRecord
		WHERE CourseCode = %s AND SessionDate = %s AND Period = %s AND MatricNumber = %s
		""",
		(course_code, session_date, period, matric_number),
	)


def get_attendance_record(
	course_code: str,
	session_date: date,
	period: int,
	matric_number: str,
) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT CourseCode, SessionDate, Period, MatricNumber, AttendanceStatus
		FROM AttendanceRecord
		WHERE CourseCode = %s AND SessionDate = %s AND Period = %s AND MatricNumber = %s
		""",
		(course_code, session_date, period, matric_number),
	)


def list_session_records(course_code: str, session_date: date, period: int) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT CourseCode, SessionDate, Period, MatricNumber, AttendanceStatus
		FROM AttendanceRecord
		WHERE CourseCode = %s AND SessionDate = %s AND Period = %s
		ORDER BY MatricNumber
		""",
		(course_code, session_date, period),
	)


def bulk_create_attendance_records(
	course_code: str,
	session_date: date,
	period: int,
	records: Iterable[tuple[str, str]],
) -> int:
	param_rows = []
	for index, (matric_number, status) in enumerate(records, start=1):
		if status not in VALID_ATTENDANCE_STATUSES:
			raise ValueError(
				f"Row {index}: invalid status '{status}'. Must be 'Present' or 'Absent'."
			)
		param_rows.append((course_code, session_date, period, matric_number, status))

	return execute_many(
		"""
		INSERT INTO AttendanceRecord (CourseCode, SessionDate, Period, MatricNumber, AttendanceStatus)
		VALUES (%s, %s, %s, %s, %s)
		ON CONFLICT DO NOTHING
		""",
		param_rows,
	)


def list_session_roster(course_code: str, session_date: date, period: int) -> list[dict[str, Any]]:
	"""All students enrolled in the course, with their status for this session (Absent if no record yet)."""
	return fetch_all(
		"""
		SELECT s.MatricNumber, s.FullName,
			   COALESCE(ar.AttendanceStatus, 'Absent') AS AttendanceStatus
		FROM Enroll e
		JOIN Student s ON s.MatricNumber = e.MatricNumber
		LEFT JOIN AttendanceRecord ar
			   ON ar.CourseCode = e.CourseCode
			  AND ar.MatricNumber = e.MatricNumber
			  AND ar.SessionDate = %s
			  AND ar.Period = %s
		WHERE e.CourseCode = %s
		ORDER BY s.FullName
		""",
		(session_date, period, course_code),
	)


def add_audit_log_entry(
	previous_status: str,
	new_status: str,
	modification_date: date,
	modification_time: time,
	course_code: str,
	session_date: date,
	period: int,
	matric_number: str,
	lecturer_id: str | None,
) -> int:
	return execute(
		"""
		INSERT INTO AuditLog (
			PreviousStatus, NewStatus, ModificationDate, ModificationTime,
			CourseCode, SessionDate, Period, MatricNumber, LecturerID
		)
		VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
		""",
		(
			previous_status,
			new_status,
			modification_date,
			modification_time,
			course_code,
			session_date,
			period,
			matric_number,
			lecturer_id,
		),
	)


def list_audit_logs(course_code: str | None = None) -> list[dict[str, Any]]:
	if course_code:
		return fetch_all(
			"""
			SELECT AuditID, PreviousStatus, NewStatus, ModificationDate, ModificationTime,
				   CourseCode, SessionDate, Period, MatricNumber, LecturerID
			FROM AuditLog
			WHERE CourseCode = %s
			ORDER BY ModificationDate DESC, ModificationTime DESC, AuditID DESC
			""",
			(course_code,),
		)

	return fetch_all(
		"""
		SELECT AuditID, PreviousStatus, NewStatus, ModificationDate, ModificationTime,
			   CourseCode, SessionDate, Period, MatricNumber, LecturerID
		FROM AuditLog
		ORDER BY ModificationDate DESC, ModificationTime DESC, AuditID DESC
		""",
	)
