# Project 02: Collections Processor

A data processing pipeline using Python's built-in collections — `defaultdict`, `Counter`, `dataclass`, and list comprehensions.

## What You'll Build

A module that processes a list of `Student` records and answers questions like:

- Which students scored highest overall?
- What are the average/min/max grades per subject?
- How are grades distributed (A/B/C/D/F)?
- Which subjects are most popular?

## Concepts Covered

| Concept | Python API |
|---|---|
| Immutable data records | `@dataclass(frozen=True)` |
| Grouping data | `collections.defaultdict` |
| Counting occurrences | `collections.Counter` |
| Sorting with key functions | `sorted(..., key=..., reverse=True)` |
| List comprehensions | `[x for x in items if condition]` |
| Type hints | `TypeVar`, `dict[str, list[Student]]` |

## Setup

```bash
uv sync
```

## What to Implement

Open `src/collections_processor/processor.py` and implement the six `# TODO` functions:

1. **`group_by_subject`** — use `defaultdict(list)` to bucket students by subject
2. **`top_students`** — sort by grade descending, return first `n`
3. **`subject_statistics`** — compute `avg`, `min`, `max` grade per subject
4. **`grade_distribution`** — count students per letter grade (A/B/C/D/F)
5. **`find_students_by_criteria`** — filter by optional `min_grade` and `subject`
6. **`most_common_subjects`** — use `Counter` to rank subjects by enrollment

## Running Tests

```bash
uv run pytest
uv run pytest -v
```

## Key Takeaways

- `defaultdict(list)` eliminates the "check if key exists before appending" pattern
- `Counter` is a dict subclass purpose-built for frequency counting — `most_common(n)` is built in
- `@dataclass(frozen=True)` makes objects immutable and hashable (safe as dict keys or set members)
- Python's `sorted()` is stable and accepts a `key=` function — always prefer it over manual sort loops
- List comprehensions with conditions are the idiomatic Python filter — avoid `filter()` + `lambda`
