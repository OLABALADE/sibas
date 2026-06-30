"""CSV parsing helpers for attendance enrollment uploads."""

from __future__ import annotations

import pandas as pd

VALID_STATUSES = {"Present", "Absent"}


class CsvValidationError(Exception):
    """Raised when an uploaded attendance CSV fails validation."""


def parse_attendance_csv(uploaded_file) -> list[tuple[str, str]]:
    """Parse and validate an attendance CSV with two columns: matric number, status.

    Returns a list of (matric_number, status) tuples.
    Raises CsvValidationError describing exactly what is wrong (and which row),
    so the caller can surface a clear message instead of failing silently.
    """
    try:
        df = pd.read_csv(uploaded_file, header=None, dtype=str)
    except Exception as exc:
        raise CsvValidationError(f"Could not read CSV file: {exc}") from exc

    if df.empty:
        raise CsvValidationError("The uploaded CSV file is empty.")

    # Allow an optional header row, e.g. "MatricNumber,Status"
    first_cell = str(df.iloc[0, 0]).strip().lower()
    if first_cell in {"matricnumber", "matric number", "matric_number", "matric"}:
        df = df.iloc[1:].reset_index(drop=True)

    if df.shape[1] != 2:
        raise CsvValidationError(
            f"CSV must have exactly 2 columns (matriculation number, status); found {df.shape[1]}."
        )

    if df.empty:
        raise CsvValidationError("The uploaded CSV file has no data rows.")

    records: list[tuple[str, str]] = []
    errors: list[str] = []

    for idx, row in df.iterrows():
        row_number = idx + 1  # 1-indexed for human-readable errors
        matric = str(row[0]).strip() if pd.notna(row[0]) else ""
        status_raw = str(row[1]).strip() if pd.notna(row[1]) else ""
        status = status_raw.capitalize()

        if not matric:
            errors.append(f"Row {row_number}: missing matriculation number.")
            continue

        if status not in VALID_STATUSES:
            errors.append(
                f"Row {row_number}: invalid status '{status_raw}' for {matric}. "
                "Only 'Present' or 'Absent' are allowed."
            )
            continue

        records.append((matric, status))

    if errors:
        raise CsvValidationError(
            f"{len(errors)} row(s) failed validation:\n" + "\n".join(errors)
        )

    return records
