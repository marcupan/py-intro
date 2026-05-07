"""Tests for collections_processor.processor module.

These tests are COMPLETE — implement the functions in processor.py to make them pass.
"""
import pytest

from collections_processor.processor import (
    Student,
    find_students_by_criteria,
    grade_distribution,
    group_by_subject,
    most_common_subjects,
    subject_statistics,
    top_students,
)

# ---------------------------------------------------------------------------
# Shared test data
# ---------------------------------------------------------------------------

STUDENTS = [
    Student("Alice", 95, "Math"),
    Student("Bob", 72, "Math"),
    Student("Carol", 88, "Physics"),
    Student("Dave", 91, "Math"),
    Student("Eve", 65, "Physics"),
    Student("Frank", 78, "Chemistry"),
    Student("Grace", 92, "Physics"),
    Student("Henry", 55, "Chemistry"),
]

# ---------------------------------------------------------------------------
# group_by_subject
# ---------------------------------------------------------------------------


def test_group_by_subject_keys() -> None:
    """Result contains exactly the subjects present in the data."""
    groups = group_by_subject(STUDENTS)
    assert set(groups.keys()) == {"Math", "Physics", "Chemistry"}


def test_group_by_subject_counts() -> None:
    """Each subject group has the correct number of students."""
    groups = group_by_subject(STUDENTS)
    assert len(groups["Math"]) == 3
    assert len(groups["Physics"]) == 3
    assert len(groups["Chemistry"]) == 2


def test_group_by_subject_members() -> None:
    """Students are placed in the correct groups."""
    groups = group_by_subject(STUDENTS)
    math_names = {s.name for s in groups["Math"]}
    assert math_names == {"Alice", "Bob", "Dave"}


# ---------------------------------------------------------------------------
# top_students
# ---------------------------------------------------------------------------


def test_top_students_returns_correct_count() -> None:
    """Returns exactly n students."""
    result = top_students(STUDENTS, n=3)
    assert len(result) == 3


def test_top_students_correct_order() -> None:
    """Top students are sorted by grade descending."""
    result = top_students(STUDENTS, n=3)
    grades = [s.grade for s in result]
    assert grades == sorted(grades, reverse=True)


def test_top_students_highest_grades() -> None:
    """The top-3 students are Alice (95), Dave (91), Grace (92)."""
    result = top_students(STUDENTS, n=3)
    names = {s.name for s in result}
    assert names == {"Alice", "Dave", "Grace"}


# ---------------------------------------------------------------------------
# subject_statistics
# ---------------------------------------------------------------------------


def test_subject_statistics_keys() -> None:
    """Stats dict contains all subjects."""
    stats = subject_statistics(STUDENTS)
    assert set(stats.keys()) == {"Math", "Physics", "Chemistry"}


def test_subject_statistics_math_avg() -> None:
    """Math average is correct: (95 + 72 + 91) / 3 = 86.0."""
    stats = subject_statistics(STUDENTS)
    assert pytest.approx(stats["Math"]["avg"], abs=0.01) == (95 + 72 + 91) / 3


def test_subject_statistics_physics_min_max() -> None:
    """Physics min=65, max=92."""
    stats = subject_statistics(STUDENTS)
    assert stats["Physics"]["min"] == 65
    assert stats["Physics"]["max"] == 92


# ---------------------------------------------------------------------------
# grade_distribution
# ---------------------------------------------------------------------------


def test_grade_distribution_all_letters_present() -> None:
    """Result always contains all five letter grades."""
    dist = grade_distribution(STUDENTS)
    assert set(dist.keys()) == {"A", "B", "C", "D", "F"}


def test_grade_distribution_counts() -> None:
    """Grade counts match expectations for STUDENTS data.

    A (90-100): Alice 95, Dave 91, Grace 92 = 3
    B (80-89): Carol 88 = 1
    C (70-79): Bob 72, Frank 78 = 2
    D (60-69): Eve 65 = 1
    F (0-59):  Henry 55 = 1
    """
    dist = grade_distribution(STUDENTS)
    assert dist["A"] == 3
    assert dist["B"] == 1
    assert dist["C"] == 2
    assert dist["D"] == 1
    assert dist["F"] == 1


# ---------------------------------------------------------------------------
# find_students_by_criteria
# ---------------------------------------------------------------------------


def test_find_students_no_criteria() -> None:
    """No criteria returns all students."""
    result = find_students_by_criteria(STUDENTS)
    assert len(result) == len(STUDENTS)


def test_find_students_by_min_grade() -> None:
    """min_grade=90 returns only students with grade >= 90."""
    result = find_students_by_criteria(STUDENTS, min_grade=90)
    assert all(s.grade >= 90 for s in result)
    assert len(result) == 3  # Alice, Dave, Grace


def test_find_students_by_subject() -> None:
    """subject filter returns only students in that subject."""
    result = find_students_by_criteria(STUDENTS, subject="Chemistry")
    assert all(s.subject == "Chemistry" for s in result)
    assert len(result) == 2


def test_find_students_combined_criteria() -> None:
    """Combined min_grade and subject filters both apply."""
    result = find_students_by_criteria(STUDENTS, min_grade=80, subject="Physics")
    # Physics students: Carol 88, Eve 65, Grace 92 — only Carol and Grace >= 80
    assert len(result) == 2
    names = {s.name for s in result}
    assert names == {"Carol", "Grace"}


# ---------------------------------------------------------------------------
# most_common_subjects
# ---------------------------------------------------------------------------


def test_most_common_subjects_returns_correct_count() -> None:
    """Returns at most n subjects."""
    result = most_common_subjects(STUDENTS, n=2)
    assert len(result) == 2


def test_most_common_subjects_order() -> None:
    """Subjects are returned most-common first."""
    result = most_common_subjects(STUDENTS, n=3)
    counts = [count for _, count in result]
    assert counts == sorted(counts, reverse=True)


def test_most_common_subjects_top_subject() -> None:
    """Math and Physics are tied as most common (3 students each)."""
    result = most_common_subjects(STUDENTS, n=1)
    subject, count = result[0]
    assert count == 3
    assert subject in {"Math", "Physics"}
