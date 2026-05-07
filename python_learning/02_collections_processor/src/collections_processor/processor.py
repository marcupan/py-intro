"""Data processing pipeline using Python built-in collections."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(frozen=True)
class Student:
    """Immutable student record."""

    name: str
    grade: int  # 0-100
    subject: str


def group_by_subject(students: list[Student]) -> dict[str, list[Student]]:
    """Group students by subject.

    Returns a dict where keys are subject names and values are lists of
    students enrolled in that subject.

    Example:
        {"Math": [Student("Alice", 95, "Math"), ...], "Physics": [...]}
    """

    d: defaultdict[str, list[Student]] = defaultdict(list)

    for student in students:
        d[student.subject].append(student)

    return dict(d)


def top_students(students: list[Student], n: int = 3) -> list[Student]:
    """Return top N students by grade (highest first) across all subjects.

    If multiple students share the same grade, their relative order is stable
    (preserves original list order).

    Args:
        students: All students
        n: How many top students to return
    """

    return sorted(students, key=lambda s: s.grade, reverse=True)[:n]


def subject_statistics(students: list[Student]) -> dict[str, dict[str, float]]:
    """Compute per-subject statistics.

    Returns:
        {subject: {"avg": float, "min": float, "max": float}}

    Example:
        {"Math": {"avg": 84.0, "min": 72, "max": 95}, ...}
    """

    students_by_subject = group_by_subject(students)

    results = {}

    for subject, students_group in students_by_subject.items():
        grades = [s.grade for s in students_group]

        avg = sum(grades) / len(grades)
        min_grade = min(grades)
        max_grade = max(grades)

        results[subject] = {"avg": avg, "min": min_grade, "max": max_grade}

    return results


def grade_distribution(students: list[Student]) -> dict[str, int]:
    """Count students per letter-grade range.

    Ranges:
        "A": 90-100
        "B": 80-89
        "C": 70-79
        "D": 60-69
        "F": 0-59

    Returns dict with counts for every letter, even if count is 0.
    """

    def letter_grade(grade: int) -> str:
        if grade >= 90:
            return "A"
        elif grade >= 80:
            return "B"
        elif grade >= 70:
            return "C"
        elif grade >= 60:
            return "D"
        else:
            return "F"

    result = Counter(letter_grade(s.grade) for s in students)

    result.setdefault("A", 0)
    result.setdefault("B", 0)
    result.setdefault("C", 0)
    result.setdefault("D", 0)
    result.setdefault("F", 0)

    return result


def find_students_by_criteria(
        students: list[Student],
        min_grade: int = 0,
        subject: str | None = None,
) -> list[Student]:
    """Filter students by optional criteria.

    Args:
        students: All students
        min_grade: Minimum grade (inclusive). Default 0 returns everyone.
        subject: If provided, only students in this subject are returned.

    Returns students satisfying ALL provided criteria.
    """

    return [s for s in students if s.grade >= min_grade and (subject is None or s.subject == subject)]


def most_common_subjects(students: list[Student], n: int = 3) -> list[tuple[str, int]]:
    """Return top N most common subjects with their student counts.

    Args:
        students: All students
        n: How many subjects to return

    Returns list of (subject_name, count) tuples, most common first.
    """

    return Counter(s.subject for s in students).most_common(n)
