"""Course, department, programme, lecturer and enrollment helpers."""

from __future__ import annotations

from typing import Any

from db.connection import execute, execute_many, fetch_all, fetch_one


def list_departments() -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT DepartmentName
		FROM Department
		ORDER BY DepartmentName
		""",
	)


def list_programmes() -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT ProgrammeName, DepartmentName
		FROM Programme
		ORDER BY ProgrammeName
		""",
	)


def list_courses() -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT CourseCode, CourseTitle, AttendanceThreshold, DepartmentName
		FROM Course
		ORDER BY CourseCode
		""",
	)


def get_course(course_code: str) -> dict[str, Any] | None:
	return fetch_one(
		"""
		SELECT CourseCode, CourseTitle, AttendanceThreshold, DepartmentName
		FROM Course
		WHERE CourseCode = %s
		""",
		(course_code,),
	)


def create_course(
	course_code: str,
	course_title: str,
	attendance_threshold: float,
	department_name: str,
) -> int:
	return execute(
		"""
		INSERT INTO Course (CourseCode, CourseTitle, AttendanceThreshold, DepartmentName)
		VALUES (%s, %s, %s, %s)
		""",
		(course_code, course_title, attendance_threshold, department_name),
	)


def update_course(
	course_code: str,
	course_title: str,
	attendance_threshold: float,
	department_name: str,
) -> int:
	return execute(
		"""
		UPDATE Course
		SET CourseTitle = %s,
			AttendanceThreshold = %s,
			DepartmentName = %s
		WHERE CourseCode = %s
		""",
		(course_title, attendance_threshold, department_name, course_code),
	)


def update_course_threshold(course_code: str, threshold: float) -> int:
	return execute(
		"""
		UPDATE Course
		SET AttendanceThreshold = %s
		WHERE CourseCode = %s
		""",
		(threshold, course_code),
	)


def assign_lecturer_to_course(course_code: str, lecturer_id: str) -> int:
	return execute(
		"""
		INSERT INTO Teach (CourseCode, LecturerID)
		VALUES (%s, %s)
		ON CONFLICT DO NOTHING
		""",
		(course_code, lecturer_id),
	)


def list_courses_by_lecturer(lecturer_id: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT c.CourseCode, c.CourseTitle, c.AttendanceThreshold, c.DepartmentName
		FROM Teach t
		JOIN Course c ON c.CourseCode = t.CourseCode
		WHERE t.LecturerID = %s
		ORDER BY c.CourseCode
		""",
		(lecturer_id,),
	)


def list_course_lecturers(course_code: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT l.LecturerID, l.FullName, l.Email, l.DepartmentName
		FROM Teach t
		JOIN Lecturer l ON l.LecturerID = t.LecturerID
		WHERE t.CourseCode = %s
		ORDER BY l.FullName
		""",
		(course_code,),
	)


def enroll_student(course_code: str, matric_number: str) -> int:
	return execute(
		"""
		INSERT INTO Enroll (CourseCode, MatricNumber, eligibilityOverride)
		VALUES (%s, %s, False)
		ON CONFLICT DO NOTHING
		""",
		(course_code, matric_number),
	)


def list_course_enrollments(course_code: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT s.MatricNumber, s.FullName, s.Email, s.Level, s.ProgrammeName, s.DepartmentName
		FROM Enroll e
		JOIN Student s ON s.MatricNumber = e.MatricNumber
		WHERE e.CourseCode = %s
		ORDER BY s.FullName
		""",
		(course_code,),
	)


def bulk_enroll(course_code: str, matric_numbers: list[str]) -> int:
	return execute_many(
		"""
		INSERT INTO Enroll (CourseCode, MatricNumber, eligibilityOverride)
		VALUES (%s, %s, False)
		ON CONFLICT DO NOTHING
		""",
		[(course_code, matric_number) for matric_number in matric_numbers],
	)

def list_programmes_in_department(department_name: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT ProgrammeName
		FROM Programme
		WHERE DepartmentName = %s
		ORDER BY ProgrammeName
		""",
		(department_name,),
	)
	
def list_courses_in_programme(programme_name: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT CourseCode, CourseTitle
		FROM Course
		WHERE ProgrammeName = %s
		ORDER BY CourseCode
		""",
		(programme_name,),
	)

def list_courses_in_department(department_name: str) -> list[dict[str, Any]]:
	return fetch_all(
		"""
		SELECT CourseCode, CourseTitle
		FROM Course
		WHERE DepartmentName = %s
		ORDER BY CourseCode
		""",
		(department_name,),
	)