"""Report and aggregation queries for dashboards and exports."""

from __future__ import annotations

from typing import Any

from db.connection import fetch_all, fetch_one


def student_course_attendance_summary(matric_number: str) -> list[dict[str, Any]]:
    return fetch_all(
        """
        WITH SessionCounts AS (
            SELECT CourseCode, COUNT(*) AS total_sessions
            FROM AttendanceSession
            GROUP BY CourseCode
        )
        SELECT
            c.CourseCode,
            c.CourseTitle,
            COALESCE(sc.total_sessions, 0) AS total_sessions,
            COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present') AS sessions_present,
            ROUND(
                CASE
                    WHEN COALESCE(sc.total_sessions, 0) = 0 THEN 0
                    ELSE (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                         / sc.total_sessions
                END,
                2
            ) AS attendance_percentage,
            c.AttendanceThreshold,
            CASE
                WHEN e.EligibilityOverride = TRUE THEN FALSE
                WHEN COALESCE(sc.total_sessions, 0) = 0 THEN FALSE
                WHEN ROUND(
                    (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                    / sc.total_sessions,
                    2
                ) < c.AttendanceThreshold THEN TRUE
                ELSE FALSE
            END AS is_ineligible
        FROM Enroll e
        JOIN Course c ON c.CourseCode = e.CourseCode
        LEFT JOIN SessionCounts sc ON sc.CourseCode = c.CourseCode
        LEFT JOIN AttendanceRecord ar
               ON ar.CourseCode = e.CourseCode
              AND ar.MatricNumber = e.MatricNumber
        WHERE e.MatricNumber = %s
        GROUP BY c.CourseCode, c.CourseTitle, c.AttendanceThreshold, e.EligibilityOverride, sc.total_sessions
        ORDER BY c.CourseCode
        """,
        (matric_number,),
    )


def student_profile_report(matric_number: str) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT s.MatricNumber, s.FullName, s.Email, s.Level, s.ProgrammeName, s.DepartmentName,
               ua.Username, ua.Role
        FROM Student s
        LEFT JOIN UserAccount ua ON ua.MatricNumber = s.MatricNumber
        WHERE s.MatricNumber = %s
        """,
        (matric_number,),
    )


def course_attendance_breakdown(course_code: str) -> list[dict[str, Any]]:
    return fetch_all(
        """
        WITH CourseSessions AS (
            SELECT CourseCode, COUNT(*) AS total_sessions
            FROM AttendanceSession
            WHERE CourseCode = %s
            GROUP BY CourseCode
        )
        SELECT
            s.MatricNumber,
            s.FullName,
            COALESCE(cs.total_sessions, 0) AS total_sessions,
            COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present') AS sessions_present,
            ROUND(
                CASE
                    WHEN COALESCE(cs.total_sessions, 0) = 0 THEN 0
                    ELSE (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                         / cs.total_sessions
                END,
                2
            ) AS attendance_percentage,
            c.AttendanceThreshold,
            CASE
                WHEN e.EligibilityOverride = TRUE THEN FALSE
                WHEN COALESCE(cs.total_sessions, 0) = 0 THEN FALSE
                WHEN ROUND(
                    (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                    / cs.total_sessions,
                    2
                ) < c.AttendanceThreshold THEN TRUE
                ELSE FALSE
            END AS is_ineligible
        FROM Enroll e
        JOIN Student s ON s.MatricNumber = e.MatricNumber
        JOIN Course c ON c.CourseCode = e.CourseCode
        LEFT JOIN CourseSessions cs ON cs.CourseCode = c.CourseCode
        LEFT JOIN AttendanceRecord ar
               ON ar.CourseCode = e.CourseCode
              AND ar.MatricNumber = e.MatricNumber
        WHERE e.CourseCode = %s
        GROUP BY s.MatricNumber, s.FullName, c.AttendanceThreshold, e.EligibilityOverride, cs.total_sessions
        ORDER BY s.FullName
        """,
        (course_code, course_code),
    )


def department_attendance_summary(department_name: str) -> list[dict[str, Any]]:
    return fetch_all(
        """
        WITH StudentAttendanceStats AS (
            SELECT 
                e.CourseCode,
                e.MatricNumber,
                e.EligibilityOverride, 
                COUNT(ar.AttendanceStatus) AS total_records,
                COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present') AS present_count,
                CASE 
                    WHEN COUNT(ar.AttendanceStatus) = 0 THEN 0.0
                    ELSE (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0) 
                         / COUNT(ar.AttendanceStatus)
                END AS student_percentage
            FROM Enroll e
            LEFT JOIN AttendanceRecord ar 
                   ON ar.CourseCode = e.CourseCode 
                  AND ar.MatricNumber = e.MatricNumber
            GROUP BY e.CourseCode, e.MatricNumber, e.EligibilityOverride
        ),
        CourseEligibilitySummary AS (
            SELECT 
                CourseCode,
                COUNT(MatricNumber) AS total_enrolled,
                COUNT(MatricNumber) FILTER (
                    WHERE student_percentage >= 80.0 OR EligibilityOverride = TRUE
                ) AS eligible_count
            FROM StudentAttendanceStats
            GROUP BY CourseCode
        ),
        SessionCounts AS (
            SELECT CourseCode, COUNT(*) AS total_sessions
            FROM AttendanceSession
            GROUP BY CourseCode
        )
        SELECT
            d.DepartmentName,
            c.CourseCode,
            c.CourseTitle,
            COALESCE(sc.total_sessions, 0) AS total_sessions,
            ROUND(
                CASE
                    WHEN COALESCE(ces.total_enrolled, 0) = 0 THEN 0.0
                    ELSE (ces.eligible_count::numeric * 100.0) / ces.total_enrolled
                END,
                2
            ) AS percentage_of_eligible_students
        FROM Department d
        JOIN Course c ON c.DepartmentName = d.DepartmentName
        LEFT JOIN SessionCounts sc ON sc.CourseCode = c.CourseCode
        LEFT JOIN CourseEligibilitySummary ces ON ces.CourseCode = c.CourseCode
        WHERE d.DepartmentName = %s
        ORDER BY c.CourseCode
        """,
        (department_name,),
    )


def system_wide_summary() -> list[dict[str, Any]]:
    return fetch_all(
        """
        WITH SessionCounts AS (
            SELECT CourseCode, COUNT(*) AS total_sessions
            FROM AttendanceSession
            GROUP BY CourseCode
        )
        SELECT
            d.DepartmentName,
            c.CourseCode,
            c.CourseTitle,
            COUNT(DISTINCT e.MatricNumber) AS enrolled_students,
            COALESCE(sc.total_sessions, 0) AS total_attendance_sessions
        FROM Department d
        JOIN Course c ON c.DepartmentName = d.DepartmentName
        LEFT JOIN Enroll e ON e.CourseCode = c.CourseCode
        LEFT JOIN SessionCounts sc ON sc.CourseCode = c.CourseCode
        GROUP BY d.DepartmentName, c.CourseCode, c.CourseTitle, sc.total_sessions
        ORDER BY d.DepartmentName, c.CourseCode;
        """,
    )


def ineligible_students() -> list[dict[str, Any]]:
    return fetch_all(
        """
        WITH SessionCounts AS (
            SELECT CourseCode, COUNT(*) AS total_sessions
            FROM AttendanceSession
            GROUP BY CourseCode
        )
        SELECT *
        FROM (
            SELECT
                s.MatricNumber,
                s.FullName,
                s.Email,
                s.DepartmentName,
                s.ProgrammeName,
                c.CourseCode,
                c.CourseTitle,
                COALESCE(sc.total_sessions, 0) AS total_sessions,
                COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present') AS sessions_present,
                ROUND(
                    CASE
                        WHEN COALESCE(sc.total_sessions, 0) = 0 THEN 0
                        ELSE (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                             / sc.total_sessions
                    END,
                    2
                ) AS attendance_percentage,
                c.AttendanceThreshold,
                CASE
                    WHEN e.EligibilityOverride = TRUE THEN FALSE
                    WHEN COALESCE(sc.total_sessions, 0) = 0 THEN FALSE
                    WHEN ROUND(
                        (COUNT(ar.AttendanceStatus) FILTER (WHERE ar.AttendanceStatus = 'Present')::numeric * 100.0)
                        / sc.total_sessions,
                        2
                    ) < c.AttendanceThreshold THEN TRUE
                    ELSE FALSE
                END AS is_ineligible
            FROM Student s
            JOIN Enroll e ON e.MatricNumber = s.MatricNumber
            JOIN Course c ON c.CourseCode = e.CourseCode
            LEFT JOIN SessionCounts sc ON sc.CourseCode = c.CourseCode
            LEFT JOIN AttendanceRecord ar
                   ON ar.CourseCode = e.CourseCode
                  AND ar.MatricNumber = e.MatricNumber
            GROUP BY s.MatricNumber, s.FullName, s.Email, s.DepartmentName, s.ProgrammeName, 
                     c.CourseCode, c.CourseTitle, c.AttendanceThreshold, e.EligibilityOverride, sc.total_sessions
        ) summary
        WHERE is_ineligible = TRUE
        ORDER BY FullName, CourseCode
        """,
    )